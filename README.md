**Wellness Companion AI App (Voice + Emotion + Personalized Audio)**

This workspace provides a mobile-ready AI backend and Next.js frontend for:
- Text emotion detection (keyword-based + optional transformer models)
- Voice emotion detection (transcription + acoustic analysis)
- Personalized TTS audio generation with name insertion using **OpenAI API only**
- Short interactive micro-interactions

## Project Structure

```
/backend
  /emotion
    text_emotion.py       # Text emotion analysis
    voice_emotion.py      # Voice emotion analysis
  /tts
    generate_audio.py     # OpenAI TTS generation
  /routes
    analyze_voice.py      # POST /analyze-voice
    analyze_text.py       # POST /analyze-text
    generate_audio.py     # POST /generate-audio
    interactions.py       # POST /interaction
  main.py                 # FastAPI app with CORS
  .env                    # API keys (OpenAI)
  requirements.txt
/frontend (Next.js 15 + TypeScript + Tailwind CSS)
  /app
    page.tsx             # Main Wellness Companion UI
    layout.tsx
    globals.css
  package.json
```

## Quick Start

### Backend

1. Create virtual environment and install dependencies:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi uvicorn python-dotenv pydantic requests python-multipart
```

2. Your OpenAI API key is already in `.env` file:
```
OPENAI_API_KEY=sk-...
```

3. Start the API server:
```powershell
cd c:\Users\dipro\ai_wellness
backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

4. Backend will be available at:
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs

### Frontend (Next.js)

1. Start the development server:
```powershell
cd c:\Users\dipro\ai_wellness\frontend
npm run dev
```

2. Open http://localhost:3000 in your browser

The frontend is a beautiful, responsive UI with:
- 📝 Text emotion analysis with visual feedback
- 🎤 Voice file upload and analysis
- 🔊 Personalized TTS audio generation with playback
- Modern design with Tailwind CSS

## Features

✅ **Text Emotion Detection** - Analyzes text and detects: calm, stressed, sad, anxious, overwhelmed, positive, neutral
✅ **Voice Emotion Analysis** - Uploads audio files for emotion detection (supports optional Whisper/librosa)
✅ **OpenAI TTS Integration** - Model `tts-1` with voices: alloy, nova, shimmer, onyx  
✅ **Personalized Audio** - Dynamically inserts user's name into generated speech
✅ **Adaptive Interactions** - Context-aware wellness prompts based on detected emotion
✅ **Next.js Frontend** - Modern, responsive UI with TypeScript and Tailwind CSS
✅ **CORS Enabled** - Backend configured for Next.js frontend communication

## API Endpoints

- **POST /analyze-text** - Analyze emotion from text
  - Body: `{"text": "your message"}`
  - Returns: `{"label": "stressed", "confidence": 0.7, "explanation": "..."}`

- **POST /analyze-voice** - Analyze emotion from voice audio file
  - Upload: multipart/form-data with `file` field
  - Returns: `{"label": "calm", "confidence": 0.8, "transcription": "..."}`

- **POST /generate-audio** - Generate personalized TTS audio
  - Body: `{"name": "Sarah", "emotion": "calm", "message": "your message", "voice_style": "calming"}`
  - Voice styles: `calming`, `warm`, `energetic`, `motivating`
  - Returns: `{"file_path": "path/to/audio.mp3", "provider": "openai"}`

- **POST /interaction** - Generate adaptive micro-interaction with audio
  - Body: `{"name": "Michael", "emotion": "stressed"}`
  - Returns: `{"script": "interaction text", "audio": {...}}`

## Testing

✅ **Backend** - Running on http://localhost:8000  
✅ **Frontend** - Running on http://localhost:3000  
✅ **OpenAI API** - Key loaded from `.env` file  
✅ **CORS** - Configured for frontend-backend communication  
✅ **TTS Generation** - Tested with OpenAI tts-1 model

## Environment Variables

Backend `.env` file (already configured):
```
OPENAI_API_KEY=sk-proj-...
```

## Notes

- TTS requires a valid OpenAI API key in `backend/.env`
- Voice emotion analysis works with keyword-based fallback if optional ML libraries aren't installed
- For enhanced emotion detection, install: `transformers`, `torch`, `librosa`, `whisper`, `numpy`
- Audio files are saved to `backend/static/audio/` and accessible via `/audio/` endpoint

## Architecture

- **Backend**: FastAPI with async support, CORS middleware for Next.js
- **Frontend**: Next.js 15 with App Router, client-side interactivity, Tailwind CSS styling
- **TTS**: OpenAI API with proper error handling and voice customization
- **Emotion Detection**: Hybrid approach (ML models + keyword heuristics)

## Next Steps

- Add user authentication and session management
- Implement real-time voice streaming
- Enhance emotion detection with multimodal ML models
- Add progress tracking and mood journaling
- Deploy to production with Docker