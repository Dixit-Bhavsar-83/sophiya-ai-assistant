import google.generativeai as genai
import os
import json
import base64
import speech_recognition as sr
from pydub import AudioSegment
import io
from typing import List, Dict

class AIService:
    def __init__(self):
        # Configure Google Gemini
        api_key = os.getenv("GOOGLE_GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_GEMINI_API_KEY not found in .env")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        self.recognizer = sr.Recognizer()
        
        print("✅ Google Gemini AI initialized!")
    
    def generate_response(self, message: str, conversation_id: str = "default") -> str:
        """Generate intelligent AI response using Google Gemini"""
        try:
            # Get conversation context
            context = self.get_conversation_context(conversation_id)
            
            # Prepare chat history for Gemini
            chat_history = []
            for msg in context:
                role = "model" if msg["role"] == "assistant" else "user"
                chat_history.append(f"{role}: {msg['content']}")
            
            full_prompt = "\n".join(chat_history) + f"\nuser: {message}\nmodel:"
            
            response = self.model.generate_content(full_prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Gemini AI Error: {e}")
            return self.get_fallback_response(message)
    
    def generate_voice_response(self, text: str) -> str:
        """Generate response for voice input"""
        return self.generate_response(text)
    
    def get_system_prompt(self) -> str:
        return """Sophia एक futuristic AI assistant है। Friendly, intelligent और helpful हो। 
        Hindi और English दोनों में बात कर सकती हो। Natural और concise responses दो।"""
    
    def get_conversation_context(self, conversation_id: str, limit: int = 10) -> List[Dict]:
        """Get recent conversation history"""
        from models import get_db_connection # pyright: ignore[reportMissingImports]
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT sender, content FROM messages 
            WHERE conversation_id = ? 
            ORDER BY timestamp DESC LIMIT ?
        """, (conversation_id, limit))
        
        messages = []
        for row in cursor.fetchall()[::-1]:  # Chronological order
            role = "assistant" if row['sender'] == 'ai' else "user"
            messages.append({"role": role, "content": row['content']})
        
        conn.close()
        return messages
    
    def get_fallback_response(self, message: str) -> str:
        """Fallback responses जब AI unavailable हो"""
        fallbacks = {
            "hello": ["Namaste! Aaj kaise madad karu?", "Hello! Kya chal raha hai?", "Hi! Boliye kya chahiye!"],
            "help": ["Main chat, voice commands, reminders सब handle kar sakti hu!", "Batao kya help chahiye?", "Yaha hu aapki help ke liye!"],
            "hindi": ["Haan bilkul Hindi mein baat kar sakti hu!", "Ji haan, Hindi perfect!", "Hindi mein hi boliye!"],
            "default": ["Bahut interesting! Aur batao?", "Samajh gayi! Kuch aur?", "Theek hai! Kya karu ab?"]
        }
        
        message_lower = message.lower()
        if any(word in message_lower for word in ["hello", "hi", "namaste", "hey"]):
            return fallbacks["hello"][0]
        elif any(word in message_lower for word in ["help", "मदद", "help karo"]):
            return fallbacks["help"][0]
        elif any(word in message_lower for word in ["hindi", "हिंदी"]):
            return fallbacks["hindi"][0]
        return fallbacks["default"][0]
    
    def speech_to_text(self, audio_base64: str) -> str:
        """Speech-to-text (Google Speech Recognition)"""
        try:
            # Decode base64 audio
            audio_bytes = base64.b64decode(audio_base64.split(",")[1] if "," in audio_base64 else audio_base64)
            audio = AudioSegment.from_file(io.BytesIO(audio_bytes))
            
            # Save temporarily
            with open("temp_audio.wav", "wb") as f:
                f.write(audio.export(format="wav"))
            
            # Recognize speech
            with sr.AudioFile("temp_audio.wav") as source:
                audio_data = self.recognizer.record(source)
                # Support Hindi too
                try:
                    text = self.recognizer.recognize_google(audio_data, language='hi-IN')
                except:
                    text = self.recognizer.recognize_google(audio_data)
            
            os.remove("temp_audio.wav")
            return text
            
        except Exception as e:
            print(f"Speech recognition error: {e}")
            return "Audio samajh nahi aaya, dobara boliye."
    
    def text_to_speech(self, text: str) -> str:
        """Text-to-speech (mock - use Google TTS in production)"""
        return f"/static/tts/{hash(text)}.mp3"
    
    def generate_smart_response(self, command: str) -> str:
        """Smart responses for commands"""
        command_lower = command.lower()
        
        if "call" in command_lower:
            return "Calling now... Phone dial kar rahi hu!"
        elif "youtube" in command_lower:
            return "YouTube khol rahi hu!"
        elif "search" in command_lower:
            return "Search kar rahi hu Google pe!"
        else:
            return "Command process ho rahi hai!"