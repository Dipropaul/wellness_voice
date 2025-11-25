from fastapi import APIRouter
from pydantic import BaseModel
from ..emotion.text_emotion import detect_emotion_text

router = APIRouter()

class TextReq(BaseModel):
    text: str


@router.post("/analyze-text")
def analyze_text(req: TextReq):
    res = detect_emotion_text(req.text)
    return res
