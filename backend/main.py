from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import pathlib

# Load environment variables from .env file in backend directory
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

from .routes import analyze_text, analyze_voice, generate_audio, interactions, ai_companion

app = FastAPI(title="Wellness Companion API")

# Configure CORS for Next.js frontend - MUST be before routes
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze_text.router)
app.include_router(analyze_voice.router)
app.include_router(generate_audio.router)
app.include_router(interactions.router)
app.include_router(ai_companion.router)

# Serve static audio files
audio_dir = pathlib.Path(__file__).parent / "static" / "audio"
audio_dir.mkdir(parents=True, exist_ok=True)
app.mount("/audio", StaticFiles(directory=str(audio_dir)), name="audio_static")


@app.get("/")
def root():
    return {"message": "Wellness Companion API - use /docs for API docs", "openai_key_set": bool(os.getenv("OPENAI_API_KEY"))}
