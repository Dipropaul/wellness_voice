from fastapi import APIRouter
from pydantic import BaseModel
from ..tts.generate_audio import generate_tts

router = APIRouter()

class InteractionReq(BaseModel):
    name: str
    emotion: str


@router.post("/interaction")
def interaction(req: InteractionReq):
    # Short adaptive micro-interaction generation
    name = req.name or "friend"
    emotion = req.emotion

    # Simple adaptive logic — extend with LLMs for richer interactions
    if emotion in ["stressed", "anxious", "overwhelmed"]:
        script = (
            f"Hi {name}, I hear that you're feeling {emotion}. Let's do a quick grounding exercise: "
            "Take a deep breath in for 4 counts, hold for 4, and out for 6. Repeat three times."
        )
        voice_style = "calming"
    elif emotion in ["sad"]:
        script = (
            f"Hi {name}, I'm sorry you're feeling sad. Here's a short affirmation: "
            "You are allowed to feel this. You are doing the best you can."
        )
        voice_style = "warm"
    elif emotion in ["positive", "calm"]:
        script = (
            f"Hi {name}, that's wonderful to hear. Here's a quick boost: "
            "Take a moment to acknowledge one thing you're proud of today."
        )
        voice_style = "energetic"
    else:
        script = f"Hi {name}, how are you feeling right now?"
        voice_style = "calming"

    # Generate audio for the script (non-blocking designs possible)
    try:
        tts_res = generate_tts(name, emotion, script, voice_style=voice_style)
    except Exception as e:
        tts_res = {"error": str(e)}

    return {"script": script, "audio": tts_res}
