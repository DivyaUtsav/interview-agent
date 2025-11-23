# Interview Practice AI Agent

A local-first, voice-enabled AI interview practice tool designed to help users prepare for various job roles through realistic mock interviews.

## Features
- **Real-time Chat**: Text-based interface for silent practice.
- **Adaptive Personas**: Handles different user types (Confused, Efficient, Chatty).
- **Comprehensive Feedback**: Provides structured feedback on strengths and weaknesses at the end of the session.
- **Local Privacy**: All audio processing happens locally.
- **Smart AI**: Powered by Groq (Llama 3 / Mixtral) for intelligent, context-aware responses.

## Architecture

The application follows a client-server architecture:

1.  **Frontend (React + Vite)**:
    *   Captures user audio using the MediaRecorder API.
    *   Sends audio blobs to the backend via REST API.
    *   Plays back the returned audio response.
    *   Displays the conversation history in a chat interface.

2.  **Backend (FastAPI)**:
    *   **STT Service**: Uses `OpenAI Whisper` (running locally) to transcribe user audio to text.
    *   **Agent Logic**: `InterviewAgent` class manages conversation history and prompts the LLM (Groq) with a persona-based system prompt.
    *   **TTS Service**: Uses `edge-tts` (running locally) to convert the AI's text response back to audio.
    *   **Orchestrator**: The `/interview/voice` endpoint coordinates the STT -> LLM -> TTS pipeline.

## Design Decisions

*   **Groq API for LLM**:
    *   *Reasoning*: Speed. Groq's LPU inference engine provides near-instant text generation, which is critical for maintaining a natural conversational flow in a voicebot.
    *   *Trade-off*: Dependency on an external API (though the heavy audio lifting is local).

*   **Stateless REST API**:
    *   *Reasoning*: Simplicity and Scalability. The backend is easy to restart or scale. Session state is currently simple (in-memory list), which is sufficient for a single-user local demo.

## Persona Handling & Adaptability

The agent is designed to adapt to different user behaviors:
*   **The Confused User**: If a user struggles, the agent provides hints without giving away the answer.
*   **The Efficient User**: For brief, correct answers, the agent quickly moves to deeper follow-up questions.
*   **The Chatty/Off-topic User**: The agent politely acknowledges the diversion but firmly steers the conversation back to the interview topic to maintain focus.

## Prerequisites
- Python 3.9+
- Node.js 16+
- FFmpeg (required for Whisper)

## Setup

### 1. Backend Setup
```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in `backend/` and add your Groq API key:
```
GROQ_API_KEY=your_key_here
```

### 2. Frontend Setup
```bash
cd frontend
npm install
```

## Running the Application

1. **Start Backend**:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. **Start Frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

3. Open `http://localhost:5173` in your browser.

## API Documentation
- `POST /interview/chat`: Send text, get text reply.
- `POST /interview/voice`: Upload audio file, get audio + text reply.
- `GET /health`: Check API status.
