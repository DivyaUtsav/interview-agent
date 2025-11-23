import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from interview_agent import InterviewAgent
from stt import get_stt_engine
from tts import get_tts_engine

load_dotenv()

app = FastAPI(title="Interview Agent API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
AUDIO_DIR = "temp_audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

# Initialize Agent
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    print("WARNING: GROQ_API_KEY not found in .env")

agent = InterviewAgent(api_key=GROQ_API_KEY or "dummy_key")

class ChatRequest(BaseModel):
    message: str

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/interview/chat")
def chat_endpoint(request: ChatRequest):
    # Get AI response
    response = agent.chat(request.message)
    
    file_id = str(uuid.uuid4())
    output_filename = f"{file_id}_output.wav"
    output_path = os.path.join(AUDIO_DIR, output_filename)
    
    try:
        tts = get_tts_engine()
        tts.speak(response, output_path)
        audio_url = f"/audio/{output_filename}"
    except Exception as e:
        print(f"TTS error in chat endpoint: {e}")
        audio_url = None
    
    return {"reply": response, "audio_url": audio_url}

@app.post("/interview/voice")
async def voice_endpoint(file: UploadFile = File(...)):
    try:
        # 1. Save uploaded audio
        file_id = str(uuid.uuid4())
        input_path = os.path.join(AUDIO_DIR, f"{file_id}_input.wav")
        
        with open(input_path, "wb") as f:
            f.write(await file.read())
            
        # 2. Transcribe (STT)
        stt = get_stt_engine()
        user_text = stt.transcribe(input_path)
        print(f"User said: {user_text}")
        
        if not user_text:
            return {"reply": "I didn't catch that.", "audio_url": None, "text": ""}

        # 3. Get AI Response
        ai_response = agent.chat(user_text)
        
        # 4. Generate Audio (TTS)
        tts = get_tts_engine()
        output_filename = f"{file_id}_output.wav"
        output_path = os.path.join(AUDIO_DIR, output_filename)
        tts.speak(ai_response, output_path)
        
        # Return URL for the audio
        return {
            "reply": ai_response,
            "audio_url": f"/audio/{output_filename}",
            "user_text": user_text
        }
        
    except Exception as e:
        print(f"Error in voice endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/audio/{filename}")
def get_audio(filename: str):
    path = os.path.join(AUDIO_DIR, filename)
    if os.path.exists(path):
        return FileResponse(path)
    raise HTTPException(status_code=404, detail="Audio not found")

@app.post("/reset")
def reset_session():
    agent.reset_session()
    return {"status": "reset"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
