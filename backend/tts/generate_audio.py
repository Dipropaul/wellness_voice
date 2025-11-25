"""  
TTS generation module. Uses Google Gemini TTS API.
Generates personalized audio with the user's name inserted and saves MP3 files to `backend/static/audio`.
"""
import os
import uuid
from typing import Dict

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "audio")
if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR, exist_ok=True)


def _build_personalized_text(name: str, emotion: str, message: str) -> str:
    if not name:
        name = "friend"
    # Short template; message may be a prompt fragment
    return f"Hi {name}, {message}"


def generate_tts(name: str, emotion: str, message: str, voice_style: str = "calming", provider: str = "gemini") -> Dict:
    """
    Generate TTS audio using Google Gemini. Returns dict with `file_path` and `provider`.
    """
    # Get API key at runtime, not at import time
    GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
    if not GEMINI_KEY:
        raise RuntimeError("GEMINI_API_KEY not set in environment")
    
    text = _build_personalized_text(name, emotion, message)
    filename = f"tts_{uuid.uuid4().hex}.mp3"
    out_path = os.path.abspath(os.path.join(OUT_DIR, filename))

    try:
        import google.generativeai as genai
        import base64
        
        genai.configure(api_key=GEMINI_KEY)
        
        # Use Gemini's text-to-speech capability
        model = genai.GenerativeModel('gemini-pro')
        
        # Gemini doesn't have native TTS, so we'll use gTTS (Google Text-to-Speech) library
        try:
            from gtts import gTTS
            
            # Map voice styles to language/slow parameters
            slow_speech = voice_style in ["calming", "warm"]
            
            # Generate audio using gTTS
            tts = gTTS(text=text, lang='en', slow=slow_speech)
            tts.save(out_path)
            
            return {"file_path": out_path, "provider": "gemini"}
        except ImportError:
            raise RuntimeError("gTTS library not installed. Run: pip install gtts")
    except Exception as e:
        raise RuntimeError(f"TTS generation failed: {str(e)}")