from fastapi import APIRouter, File, UploadFile
from ..emotion.voice_emotion import analyze_voice
import shutil
import os

router = APIRouter()

@router.post("/analyze-voice")
async def analyze_voice_endpoint(file: UploadFile = File(...)):
    # Save uploaded file to temp path
    temp_dir = os.path.join(os.path.dirname(__file__), "..", "static", "audio")
    os.makedirs(temp_dir, exist_ok=True)
    dest = os.path.join(temp_dir, f"upload_{file.filename}")
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    res = analyze_voice(dest)
    return res
