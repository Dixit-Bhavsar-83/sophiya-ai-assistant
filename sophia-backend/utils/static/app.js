class SophiaAI {
    constructor() {
        this.isActive = false;
        this.currentScreen = 'main';
        this.conversations = [];
        this.learningMemory = [];
        this.isListening = false;
        this.audioContext = null;
        this.analyser = null;
        this.dataArray = null;
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.initAudio();
        this.showLearningMessage();
        this.updateCSSAnimations();
    }

    bindEvents() {
        // Main screen buttons
        document.getElementById('mic-btn').addEventListener('click', () => this.showMicScreen());
        document.getElementById('chat-btn').addEventListener('click', () => this.showChatScreen());
        
        // Chat screen
        document.getElementById('back-btn').addEventListener('click', () => this.showMainScreen());
        document.getElementById('mic-back-btn').addEventListener('click', () => this.showMainScreen());
        document.getElementById('send-btn').addEventListener('click', () => this.sendMessage());
        document.getElementById('message-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
        
        // Touch/click effects
        document.querySelectorAll('button').forEach(btn => {
            btn.addEventListener('touchstart', this.rippleEffect);
            btn.addEventListener('mousedown', this.rippleEffect);
        });
    }

    rippleEffect(e) {
        const button = e.currentTarget;
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        const ripple = document.createElement('span');
        ripple.style.cssText = `
            position: absolute;
            width: ${size}px;
            height: ${size}px;
            left: ${x}px;
            top: ${y}px;
            background: radial-gradient(circle, rgba(255,255,255,0.4) 0%, transparent 70%);
            border-radius: 50%;
            transform: scale(0);
            animation: ripple 0.6s ease-out;
            pointer-events: none;
        `;
        
        button.appendChild(ripple);
        setTimeout(() => ripple.remove(), 600);
    }

    // Screen Navigation
    showMainScreen() {
        document.getElementById('main-screen').style.opacity = '1';
        document.getElementById('main-screen').style.visibility = 'visible';
        document.getElementById('main-screen').style.transform = 'translateY(0)';
        
        document.getElementById('chat-screen').style.opacity = '0';
        document.getElementById('chat-screen').style.visibility = 'hidden';
        document.getElementById('chat-screen').style.transform = 'translateY(20px)';
        
        document.getElementById('mic-screen').style.opacity = '0';
        document.getElementById('mic-screen').style.visibility = 'hidden';
        document.getElementById('mic-screen').style.transform = 'translateY(20px)';
        
        this.currentScreen = 'main';
        this.stopListening();
    }

    showChatScreen() {
        document.getElementById('main-screen').style.opacity = '0';
        document.getElementById('main-screen').style.visibility = 'hidden';
        document.getElementById('main-screen').style.transform = 'translateY(-20px)';
        
        document.getElementById('chat-screen').style.opacity = '1';
        document.getElementById('chat-screen').style.visibility = 'visible';
        document.getElementById('chat-screen').style.transform = 'translateY(0)';
        
        document.getElementById('mic-screen').style.opacity = '0';
        document.getElementById('mic-screen').style.visibility = 'hidden';
        
        this.currentScreen = 'chat';
        setTimeout(() => {
            document.getElementById('messages').scrollTop = document.getElementById('messages').scrollHeight;
        }, 300);
    }

    showMicScreen() {
        document.getElementById('main-screen').style.opacity = '0';
        document.getElementById('main-screen').style.visibility = 'hidden';
        
        document.getElementById('chat-screen').style.opacity = '0';
        document.getElementById('chat-screen').style.visibility = 'hidden';
        
        document.getElementById('mic-screen').style.opacity = '1';
        document.getElementById('mic-screen').style.visibility = 'visible';
        document.getElementById('mic-screen').style.transform = 'translateY(0)';
        
        this.currentScreen = 'mic';
        this.startListening();
    }

    // Audio Processing
    initAudio() {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            console.log('Audio not supported');
            return;
        }
    }

    async startListening() {
        try {
            this.isListening = true;
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
            this.analyser = this.audioContext.createAnalyser();
            const microphone = this.audioContext.createMediaStreamSource(stream);
            
            this.analyser.fftSize = 256;
            const bufferLength = this.analyser.frequencyBinCount;
            this.dataArray = new Uint8Array(bufferLength);
            
            microphone.connect(this.analyser);
            this.animateWaveform();
            
            document.getElementById('mic-status').textContent = 'Listening...';
            document.getElementById('mic-orb').classList.add('animate-ping');
            
        } catch (err) {
            console.error('Error accessing microphone:', err);
            document.getElementById('mic-status').textContent = 'Microphone access denied';
        }
    }

    stopListening() {
        this.isListening = false;
        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }
        document.getElementById('mic-status').textContent = 'Stopped';
        document.getElementById('mic-orb').classList.remove('animate-ping');
    }

    animateWaveform() {
        if (!this.isListening || !this.analyser) return;
        
        const container = document.getElementById('mic-waveform');
        container.innerHTML = '';
        
        requestAnimationFrame(() => this.animateWaveform());
        
        this.analyser.getByteFrequencyData(this.dataArray);
        
        const barWidth = (container.clientWidth / this.dataArray.length) * 2.5;
        let x = 0;
        
        for (let i = 0; i < this.dataArray.length; i++) {
            const barHeight = (this.dataArray[i] / 256) * (container.clientHeight * 0.8);
            
            const bar = document.createElement('div');
            bar.style.cssText = `
                position: absolute;
                bottom: 0;
                left: ${x}px;
                width: ${barWidth}px;
                height: ${barHeight}px;
                background: linear-gradient(to top, #00d4ff, #8b5cf6);
                border-radius: 0 0 10px 10px;
                transform-origin: bottom;
                animation: wave 0.1s ease-out;
            `;
            container.appendChild(bar);
            
            x += barWidth + 1;
        }
    }

    // Chat Functionality
    async sendMessage() {
        const input = document.getElementById('message-input');
        const message = input.value.trim();
        
        if (!message) return;
        
        // Add user message
        this.addMessage('user', message);
        input.value = '';
        
        // Simulate AI typing
        const aiResponse = await this.generateAIResponse(message);
        this.addMessage('ai', aiResponse);
    }

    addMessage(sender, text) {
        const messagesContainer = document.getElementById('messages');
        const messageDiv = document.createElement('div');
        
        messageDiv.className = `flex ${sender === 'user' ? 'justify-end' : 'justify-start'} animate-fadeInSlideUp`;
        
        if (sender === 'user') {
            messageDiv.innerHTML = `
                <div class="max-w-xs lg:max-w-md bg-gradient-to-r from-sophia-neon to-sophia-blue text-white px-6 py-4 rounded-2xl rounded-br-sm shadow-2xl neon-glow">
                    ${text}
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="max-w-xs lg:max-w-md glass p-6 rounded-2xl rounded-bl-sm shadow-2xl relative overflow-hidden">
                    <div class="absolute -top-4 -right-4 w-8 h-8 bg-gradient-to-r from-sophia-purple to-sophia-neon rounded-2xl animate-pulse"></div>
                    <div id="typing-indicator" class="typing-animation mb-2"></div>
                    <div id="ai-message-text" class="text-white leading-relaxed"></div>
                </div>
            `;
            
            // Typewriter effect for AI
            this.typeWriter(messageDiv.querySelector('#ai-message-text'), text);
        }
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        // Learn from conversation
        this.learnFromConversation(sender, text);
    }

    typeWriter(element, text, speed = 30) {
        let i = 0;
        element.innerHTML = '';
        
        const type = () => {
            if (i < text.length) {
                element.innerHTML += text.charAt(i);
                i++;
                setTimeout(type, speed);
            }
        };
        type();
    }

    async generateAIResponse(message) {
        // Simulate AI thinking with realistic responses
        const responses = {
            greeting: ['Hello! How can I help you today?', 'Hi there! What\'s on your mind?', 'Hey! Ready to assist you!'],
            help: ['I can help with chat, voice commands, reminders, and more!', 'Here to help! What do you need?', 'Tell me how I can assist!'],
            default: ['That\'s interesting! Tell me more.', 'I understand. What else?', 'Got it! Anything specific?']
        };
        
        // Simple intent matching
        if (message.toLowerCase().includes('hello') || message.toLowerCase().includes('hi')) {
            return responses.greeting[Math.floor(Math.random() * responses.greeting.length)];
        } else if (message.toLowerCase().includes('help')) {
            return responses.help[Math.floor(Math.random() * responses.help.length)];
        }
        
        // Simulate backend delay
        await new Promise(resolve => setTimeout(resolve, 800 + Math.random() * 1200));
        return responses.default[Math.floor(Math.random() * responses.default.length)];
    }

    // Learning System
    learnFromConversation(sender, text) {
        if (sender === 'user' && text.length > 5) {
            this.learningMemory.push({
                timestamp: new Date(),
                content: text,
                context: 'user_input'
            });
            this.showLearningMessage();
        }
    }

    showLearningMessage() {
        const indicator = document.getElementById('learning-indicator');
        const messages = [
            'Today I learned something new from you...',
            'Processing your wisdom ✨',
            'Memory updated! Thank you 🙏',
            'Growing smarter every day 🌱',
            'Your input helps me evolve 🚀'
        ];
        
        const randomMsg = messages[Math.floor(Math.random() * messages.length)];
        indicator.textContent = randomMsg;
        indicator.style.opacity = '1';
        indicator.style.transform = 'translateY(0)';
        
        setTimeout(() => {
            indicator.style.opacity = '0';
            indicator.style.transform = 'translateY(16px)';
        }, 4000);
    }

    // Utility Methods
    updateCSSAnimations() {
        const style = document.createElement('style');
        style.textContent = `
            @keyframes shimmer {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            @keyframes spin-slow {
                from { transform: rotate(0deg); }
                to { transform: rotate(360deg); }
            }
            @keyframes wave {
                0%, 100% { transform: scaleY(1); }
                50% { transform: scaleY(1.1); }
            }
            @keyframes fadeInSlideUp {
                from {
                    opacity: 0;
                    transform: translateY(20px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
            @keyframes ripple {
                to {
                    transform: scale(2);
                    opacity: 0;
                }
            }
            @keyframes typing {
                0%, 60%, 100% { transform: translateX(0); }
                30% { transform: translateX(-5px); }
            }
            .typing-animation::after {
                content: '';
                animation: typing 1.4s infinite;
            }
            .animate-spin-slow { animation: spin-slow 20s linear infinite; }
            .animate-shimmer { animation: shimmer 3s infinite; }
            .animate-fadeInSlideUp { animation: fadeInSlideUp 0.5s ease-out; }
        `;
        document.head.appendChild(style);
    }
}

// Initialize Sophia AI when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.sophia = new SophiaAI();
    
    // PWA Service Worker
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js');
    }
});

// Global touch handling for mobile
document.addEventListener('touchstart', function() {}, true);

