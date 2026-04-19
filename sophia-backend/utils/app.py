from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import uvicorn
import os
from dotenv import load_dotenv

from models import init_db
from services.ai_service import AIService
from services.memory_service import MemoryService
from services.command_service import CommandService # pyright: ignore[reportMissingImports]

load_dotenv()

app = FastAPI(title="Sophia AI Backend", version="1.0.0")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (Frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize services
ai_service = AIService()
memory_service = MemoryService()
command_service = CommandService()

@app.on_event("startup")
async def startup_event():
    init_db()
    print("🚀 Sophia AI Backend Started!")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("static/index.html") as f:
        return f.read()

# Chat API
@app.post("/api/chat")
async def chat_endpoint(message: dict):
    """Main chat endpoint"""
    user_message = message.get("message", "")
    conversation_id = message.get("conversation_id", "default")
    
    # Get AI response
    response = ai_service.generate_response(user_message, conversation_id)
    
    # Save to memory
    memory_service.save_interaction(conversation_id, user_message, response)
    
    return {
        "response": response,
        "conversation_id": conversation_id,
        "timestamp": memory_service.get_current_time()
    }

# Voice API
@app.post("/api/voice")
async def voice_endpoint(audio_data: dict):
    """Speech-to-text and response"""
    audio_base64 = audio_data.get("audio")
    text = ai_service.speech_to_text(audio_base64)
    
    response = ai_service.generate_voice_response(text)
    return {"text": text, "response": response}

# WebSocket for real-time chat
@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            message = eval(data)  # Be careful in production!
            
            response = ai_service.generate_response(message["message"])
            await websocket.send_text(str({
                "response": response,
                "type": "message"
            }))
    except WebSocketDisconnect:
        print("Client disconnected")

# Command processing
@app.post("/api/commands")
async def process_command(command: dict):
    """Process smart commands like 'call Rahul', 'open YouTube'"""
    cmd = command.get("command", "")
    result = command_service.execute_command(cmd)
    return {"success": True, "result": result}

# Memory & Learning
@app.get("/api/memory/{conversation_id}")
async def get_memory(conversation_id: str):
    """Get conversation history"""
    return memory_service.get_conversation(conversation_id)

@app.post("/api/learn")
async def learn_from_user(data: dict):
    """Store learning data"""
    content = data.get("content")
    memory_service.store_learning(content)
    return {"status": "learned"}

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "services": "all-online"}

from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "services": "all-online"}

@app.post("/api/tts")
async def text_to_speech(text_data: dict):
    text = text_data.get("text")
    return {"audio_url": "dummy-url"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)