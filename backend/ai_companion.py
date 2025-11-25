"""
AI Wellness Companion - Contextual Response Generator
Uses emotion history and user context to generate empathetic, personalized guidance
"""
from typing import Dict, List
import os

def generate_contextual_response(
    emotion: str,
    transcription: str,
    user_name: str,
    emotion_history: List[Dict] = None
) -> str:
    """
    Generate contextual, empathetic response based on user's emotional state and history.
    """
    if not user_name:
        user_name = "friend"
    
    # Analyze emotional pattern
    is_persistent = False
    if emotion_history and len(emotion_history) >= 2:
        recent_emotions = [e.get("label") for e in emotion_history[-3:]]
        if emotion in recent_emotions and recent_emotions.count(emotion) >= 2:
            is_persistent = True
    
    # Context-aware personalized responses
    responses = {
        "stressed": {
            "first_time": f"Hi {user_name}, I can sense you're feeling stressed right now. Let's take a moment together. Try this: breathe in slowly for 4 counts, hold for 4, and release for 6. You've got this.",
            "persistent": f"{user_name}, I've noticed you've been feeling stressed lately. This is important - your well-being matters. Let's do a quick grounding exercise: name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste. I'm here with you."
        },
        "anxious": {
            "first_time": f"Hi {user_name}, I hear that you're feeling anxious. It's completely normal to feel this way. Let's ground ourselves together. Place your feet flat on the floor and take three deep breaths with me. You're safe.",
            "persistent": f"{user_name}, anxiety has been showing up for you recently. Remember, you've handled difficult moments before, and you can handle this too. Let's practice a 5-4-3-2-1 grounding technique together. You're not alone in this."
        },
        "sad": {
            "first_time": f"Hi {user_name}, I'm here with you. It's okay to feel sad - your feelings are completely valid. Take your time, and know that this feeling won't last forever. You're allowed to feel this way.",
            "persistent": f"{user_name}, I've noticed sadness has been present for you. Please know that it's okay to reach out for support - whether to friends, family, or a professional. You don't have to carry this alone. I'm here for you, and there are people who care."
        },
        "overwhelmed": {
            "first_time": f"Hi {user_name}, feeling overwhelmed is a sign that you care deeply. Let's break things down together. Take one breath at a time. What's the smallest step you can take right now? Just one thing.",
            "persistent": f"{user_name}, you've been carrying a lot lately. It's time to give yourself permission to rest and ask for help. You don't have to do everything at once. Let's prioritize - what truly matters most right now?"
        },
        "positive": {
            "first_time": f"Hi {user_name}, that's wonderful! I can feel your positive energy. Take a moment to really appreciate this feeling. What's bringing you joy right now? Savoring these moments is important.",
            "persistent": f"{user_name}, I love seeing this positive energy from you! You've been in such a good space lately. Keep nurturing what brings you joy - you deserve all of this happiness."
        },
        "calm": {
            "first_time": f"Hi {user_name}, I'm glad you're feeling calm. This peaceful state is beautiful - let's honor it. Take a deep breath and let this tranquility settle in. You've created this space for yourself.",
            "persistent": f"{user_name}, you've been maintaining such beautiful calmness. This shows real growth and self-awareness. Keep practicing what brings you this peace. You're doing amazing."
        },
        "neutral": {
            "first_time": f"Hi {user_name}, thank you for checking in. How are things really going for you? Sometimes neutral feelings are just a pause before something shifts. I'm here to listen.",
            "persistent": f"{user_name}, I've noticed you've been in a neutral space. That's perfectly okay - not every moment needs to be high or low. How would you like to spend your energy today?"
        }
    }
    
    # Get appropriate response
    emotion_responses = responses.get(emotion, responses["neutral"])
    message = emotion_responses["persistent"] if is_persistent else emotion_responses["first_time"]
    
    # Add transcription context if available
    if transcription:
        # If transcription mentions specific concerns, acknowledge them
        concern_keywords = {
            "work": "I hear work is on your mind.",
            "sleep": "Sleep is so important for your well-being.",
            "relationship": "Relationships can be complex and challenging.",
            "health": "Your health concerns are valid and important.",
            "money": "Financial stress is very real and it's okay to feel worried.",
            "family": "Family matters can bring up many emotions.",
        }
        
        for keyword, acknowledgment in concern_keywords.items():
            if keyword in transcription.lower():
                message += f" {acknowledgment}"
                break
    
    return message


def should_send_notification(emotion: str, confidence: float, emotion_history: List[Dict] = None) -> Dict:
    """
    Determine if a notification should be sent based on emotional state.
    Returns: {send: bool, priority: str, message: str}
    """
    high_priority_emotions = ["stressed", "anxious", "sad", "overwhelmed"]
    
    # Check if emotion is concerning
    if emotion not in high_priority_emotions:
        return {"send": False, "priority": "none", "message": ""}
    
    # Check confidence level
    if confidence < 0.6:
        return {"send": False, "priority": "none", "message": ""}
    
    # Check for persistent negative emotions
    is_persistent = False
    if emotion_history and len(emotion_history) >= 2:
        recent_emotions = [e.get("label") for e in emotion_history[-3:]]
        if emotion in recent_emotions and recent_emotions.count(emotion) >= 2:
            is_persistent = True
    
    priority = "high" if is_persistent else "medium"
    
    messages = {
        "stressed": {
            "medium": "🌟 You seem stressed. Take a moment for yourself - a short break can help.",
            "high": "⚠️ You've been stressed for a while. Consider taking a longer break or reaching out to someone you trust."
        },
        "anxious": {
            "medium": "🫂 Feeling anxious? Try a quick breathing exercise or step outside for fresh air.",
            "high": "⚠️ Anxiety has been persistent. Please consider talking to someone - a friend, family member, or professional."
        },
        "sad": {
            "medium": "💙 It's okay to feel sad. Be gentle with yourself today.",
            "high": "⚠️ You've been feeling down lately. Please reach out to someone - you don't have to go through this alone."
        },
        "overwhelmed": {
            "medium": "🌊 Feeling overwhelmed? Try breaking tasks into smaller steps.",
            "high": "⚠️ You've been overwhelmed for some time. It's okay to ask for help or delegate responsibilities."
        }
    }
    
    message = messages.get(emotion, {}).get(priority, "Check in with yourself - your well-being matters.")
    
    return {"send": True, "priority": priority, "message": message}
