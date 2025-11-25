from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from ..ai_companion import generate_contextual_response, should_send_notification

router = APIRouter()

class EmotionEntry(BaseModel):
    label: str
    confidence: float
    timestamp: Optional[str] = None

class ContextualRequest(BaseModel):
    emotion: str
    transcription: str
    user_name: str
    emotion_history: List[EmotionEntry] = []

class NotificationCheckRequest(BaseModel):
    emotion: str
    confidence: float
    emotion_history: List[EmotionEntry] = []


@router.post("/contextual-response")
def get_contextual_response(req: ContextualRequest):
    """
    Generate contextual, empathetic response based on user's emotional state and history.
    """
    history_dicts = [{"label": e.label, "confidence": e.confidence} for e in req.emotion_history]
    
    message = generate_contextual_response(
        emotion=req.emotion,
        transcription=req.transcription,
        user_name=req.user_name,
        emotion_history=history_dicts
    )
    
    return {"message": message, "emotion": req.emotion}


@router.post("/check-notification")
def check_notification(req: NotificationCheckRequest):
    """
    Check if a notification should be sent based on emotional state.
    """
    history_dicts = [{"label": e.label, "confidence": e.confidence} for e in req.emotion_history]
    
    notification = should_send_notification(
        emotion=req.emotion,
        confidence=req.confidence,
        emotion_history=history_dicts
    )
    
    return notification
