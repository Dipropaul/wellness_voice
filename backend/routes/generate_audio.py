from fastapi import APIRouter
from pydantic import BaseModel
from ..tts.generate_audio import generate_tts

router = APIRouter()

class TTSReq(BaseModel):
    name: str
    emotion: str
    message: str
    voice_style: str = "calming"
    provider: str = "openai"


@router.post("/generate-audio")
def generate_audio(req: TTSReq):
    try:
        # Generate TTS (saves file to backend/static/audio)
        res = generate_tts(req.name, req.emotion, req.message, req.voice_style, req.provider)
        res["success"] = True
        return res
    except RuntimeError as e:
        error_msg = str(e)
        # Check if it's a quota error
        if "quota" in error_msg.lower() or "429" in error_msg:
            return {"success": False, "error": "TTS quota exceeded", "message": req.message}
        else:
            return {"success": False, "error": "TTS generation failed", "message": req.message}
