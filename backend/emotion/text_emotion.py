"""  
Text-based emotion detection module with comprehensive analysis.
Analyzes: sentiment, emotional intensity, tone, urgency, emotional depth, patterns.
Uses Hugging Face transformers pipeline when available.
Maps model labels to: calm, stressed, sad, anxious, overwhelmed, positive, neutral
Returns label, confidence, detailed explanation, tone, intensity, and concerns.
"""
from typing import Dict, List
import re

try:
    from transformers import pipeline
    _PIPE_AVAILABLE = True
except Exception:
    _PIPE_AVAILABLE = False

# Target labels for the wellness app
TARGET_LABELS = ["calm", "stressed", "sad", "anxious", "overwhelmed", "positive", "neutral"]

# Enhanced mapping from emotion model labels to target labels
_LABEL_MAP = {
    "joy": "positive",
    "love": "positive",
    "surprise": "overwhelmed",
    "anger": "stressed",
    "sadness": "sad",
    "fear": "anxious",
    "disgust": "stressed",
}

# Intensity indicators
_INTENSITY_WORDS = {
    "high": ["very", "extremely", "so", "really", "totally", "completely", "absolutely", "incredibly"],
    "urgent": ["help", "can't", "never", "always", "desperate", "urgent", "critical"],
    "negative": ["hate", "terrible", "awful", "horrible", "worst", "nightmare"],
    "positive": ["love", "amazing", "wonderful", "fantastic", "best", "great"],
}

# Tone indicators
_TONE_PATTERNS = {
    "questioning": r"\?|what|how|why|when|where|who",
    "exclamatory": r"!|wow|oh|ah",
    "reflective": r"think|feel|believe|wonder|maybe|perhaps",
    "direct": r"^(I am|I'm|I feel|I have)",
}

_model = None

if _PIPE_AVAILABLE:
    try:
        _model = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", top_k=5)
    except Exception:
        _model = None
def _analyze_intensity(text: str) -> Dict:
    """Analyze emotional intensity and urgency."""
    low = text.lower()
    intensity = "moderate"
    urgency = False
    factors = []
    
    # Check for intensity amplifiers
    high_count = sum(1 for word in _INTENSITY_WORDS["high"] if word in low)
    if high_count >= 2:
        intensity = "high"
        factors.append(f"Multiple intensity amplifiers ({high_count} found)")
    elif high_count >= 1:
        intensity = "elevated"
        factors.append("Intensity amplifiers present")
    
    # Check for urgency indicators
    urgent_words = [w for w in _INTENSITY_WORDS["urgent"] if w in low]
    if urgent_words:
        urgency = True
        factors.append(f"Urgency detected: '{', '.join(urgent_words[:2])}'")
    
    # Check for extreme language
    negative_extreme = [w for w in _INTENSITY_WORDS["negative"] if w in low]
    if negative_extreme:
        intensity = "high"
        factors.append(f"Extreme negative language: '{', '.join(negative_extreme[:2])}'")
    
    return {"intensity": intensity, "urgency": urgency, "factors": factors}


def _analyze_tone(text: str) -> Dict:
    """Analyze communication tone and style."""
    tones = []
    
    for tone_name, pattern in _TONE_PATTERNS.items():
        if re.search(pattern, text.lower()):
            tones.append(tone_name)
    
    # Analyze capitalization (shouting)
    caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    if caps_ratio > 0.5:
        tones.append("emphatic/shouting")
    
    # Analyze punctuation density
    exclamation_count = text.count('!')
    question_count = text.count('?')
    if exclamation_count >= 2:
        tones.append("highly expressive")
    if question_count >= 2:
        tones.append("seeking answers")
    
    return {"tones": tones if tones else ["neutral"], "emphasis": caps_ratio > 0.3}


def _extract_concerns(text: str) -> List[str]:
    """Extract specific concerns mentioned in the text."""
    concerns = []
    concern_keywords = {
        "work/career": ["work", "job", "boss", "career", "office", "colleague", "deadline"],
        "relationships": ["relationship", "partner", "spouse", "boyfriend", "girlfriend", "marriage", "divorce"],
        "family": ["family", "parent", "mother", "father", "child", "kids", "sibling"],
        "health": ["health", "sick", "pain", "doctor", "hospital", "medical", "illness"],
        "financial": ["money", "debt", "bill", "financial", "broke", "afford", "payment"],
        "sleep": ["sleep", "insomnia", "tired", "exhausted", "rest", "fatigue"],
        "social": ["friend", "lonely", "alone", "isolated", "social", "people"],
        "self-worth": ["worthless", "useless", "failure", "not good enough", "inadequate"],
    }
    
    low = text.lower()
    for concern, keywords in concern_keywords.items():
        if any(kw in low for kw in keywords):
            concerns.append(concern)
    
    return concerns


def detect_emotion_text(text: str) -> Dict:
    """
    Comprehensive emotion detection from text. Returns:
    {
        "label": str (primary emotion),
        "confidence": float,
        "explanation": str (detailed analysis),
        "tone": dict (communication style),
        "intensity": dict (emotional intensity),
        "concerns": list (identified concerns),
        "secondary_emotions": list (additional detected emotions)
    }
    """
    if not text or len(text.strip()) == 0:
        return {
            "label": "neutral",
            "confidence": 0.0,
            "explanation": "No text provided for analysis.",
            "tone": {"tones": ["neutral"], "emphasis": False},
            "intensity": {"intensity": "none", "urgency": False, "factors": []},
            "concerns": [],
            "secondary_emotions": []
        }

    # Analyze intensity, tone, and concerns
    intensity_data = _analyze_intensity(text)
    tone_data = _analyze_tone(text)
    concerns = _extract_concerns(text)
    
    explanation_parts = []
    secondary_emotions = []
    
    if _model:
        try:
            res = _model(text)
            # res is list of dicts: [{label:..., score:...}, ...]
            top = res[0]
            raw_label = top["label"].lower()
            score = float(top["score"])
            
            # Get secondary emotions
            for emotion in res[1:4]:  # top 3 secondary emotions
                if emotion["score"] > 0.15:
                    mapped_secondary = _LABEL_MAP.get(emotion["label"].lower(), emotion["label"].lower())
                    secondary_emotions.append({
                        "label": mapped_secondary,
                        "confidence": float(emotion["score"])
                    })
            
            mapped = _LABEL_MAP.get(raw_label, "neutral")
            
            # Adjust confidence based on intensity and concerns
            adjusted_confidence = score
            if intensity_data["urgency"]:
                adjusted_confidence = min(1.0, score + 0.1)
                explanation_parts.append("Urgency detected, increasing confidence")
            
            explanation_parts.append(f"Primary emotion: '{raw_label}' → '{mapped}' (confidence: {score:.2f})")
            
            if secondary_emotions:
                sec_str = ", ".join([f"{e['label']} ({e['confidence']:.2f})" for e in secondary_emotions[:2]])
                explanation_parts.append(f"Secondary emotions: {sec_str}")
            
            explanation_parts.append(f"Emotional intensity: {intensity_data['intensity']}")
            
            if intensity_data["factors"]:
                explanation_parts.append(f"Intensity factors: {'; '.join(intensity_data['factors'])}")
            
            if tone_data["tones"] != ["neutral"]:
                explanation_parts.append(f"Communication tone: {', '.join(tone_data['tones'])}")
            
            if concerns:
                explanation_parts.append(f"Identified concerns: {', '.join(concerns)}")
            
            return {
                "label": mapped,
                "confidence": adjusted_confidence,
                "explanation": " | ".join(explanation_parts),
                "tone": tone_data,
                "intensity": intensity_data,
                "concerns": concerns,
                "secondary_emotions": secondary_emotions
            }
        except Exception as e:
            explanation_parts.append(f"Model processing error: {e}")

    # Enhanced fallback heuristic if transformers not available
    low = text.lower()
    label = "neutral"
    confidence = 0.5
    
    # Multi-keyword detection with scoring
    emotion_scores = {
        "stressed": sum(2 if w in low else 0 for w in ["stress", "stressed", "angry", "anger", "mad", "frustrat", "irritat", "overwhelm", "pressure", "tense"]),
        "sad": sum(2 if w in low else 0 for w in ["sad", "unhappy", "depressed", "down", "hopeless", "miserable", "cry", "upset"]),
        "anxious": sum(2 if w in low else 0 for w in ["anxious", "anxiety", "nervous", "scared", "fear", "worry", "panic", "afraid"]),
        "overwhelmed": sum(2 if w in low else 0 for w in ["overwhelm", "too much", "can't cope", "drowning", "buried", "swamped"]),
        "positive": sum(2 if w in low else 0 for w in ["happy", "great", "good", "joy", "excited", "wonderful", "love", "amazing"]),
        "calm": sum(2 if w in low else 0 for w in ["calm", "peace", "relax", "tranquil", "serene", "content", "peaceful"]),
    }
    
    # Get highest scoring emotion
    if max(emotion_scores.values()) > 0:
        label = max(emotion_scores, key=emotion_scores.get)
        confidence = min(0.85, 0.5 + (emotion_scores[label] * 0.1))
        explanation_parts.append(f"Keyword-based detection: '{label}' (score: {emotion_scores[label]})")
    else:
        explanation_parts.append("No strong emotional signals detected")
    
    # Boost confidence with intensity indicators
    if intensity_data["intensity"] == "high":
        confidence = min(0.95, confidence + 0.15)
    elif intensity_data["intensity"] == "elevated":
        confidence = min(0.90, confidence + 0.10)
    
    explanation_parts.append(f"Emotional intensity: {intensity_data['intensity']}")
    
    if tone_data["tones"] != ["neutral"]:
        explanation_parts.append(f"Communication tone: {', '.join(tone_data['tones'])}")
    
    if concerns:
        explanation_parts.append(f"Identified concerns: {', '.join(concerns)}")
    
    return {
        "label": label,
        "confidence": confidence,
        "explanation": " | ".join(explanation_parts) if explanation_parts else "Neutral emotional state",
        "tone": tone_data,
        "intensity": intensity_data,
        "concerns": concerns,
        "secondary_emotions": []
    }
