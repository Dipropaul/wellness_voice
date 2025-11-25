"""  
Comprehensive voice emotion analysis pipeline:
- Transcribe audio using Google Gemini API
- Extract basic acoustic features if available
- Analyze transcribed text for emotion (primary method)
- Combine acoustic and text analysis for holistic assessment
Returns: {label, confidence, transcription, acoustic_analysis, text_analysis}
"""
from typing import Dict, List
import os
import pathlib
from dotenv import load_dotenv

# Load environment variables
env_path = pathlib.Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

try:
    import numpy as np
    _NUMPY_AVAILABLE = True
except Exception:
    _NUMPY_AVAILABLE = False

try:
    from pydub import AudioSegment
    _PYDUB_AVAILABLE = True
except Exception:
    _PYDUB_AVAILABLE = False

try:
    import google.generativeai as genai
    _GEMINI_AVAILABLE = True
except Exception:
    _GEMINI_AVAILABLE = False

from .text_emotion import detect_emotion_text


def _convert_audio_to_wav(input_path: str) -> str:
    """Convert any audio format to WAV for processing."""
    if not _PYDUB_AVAILABLE:
        return input_path
    
    try:
        # Get output path
        base_path = os.path.splitext(input_path)[0]
        output_path = f"{base_path}_converted.wav"
        
        # Load and convert audio
        audio = AudioSegment.from_file(input_path)
        audio = audio.set_frame_rate(16000).set_channels(1)  # Mono, 16kHz
        audio.export(output_path, format="wav")
        
        return output_path
    except Exception as e:
        print(f"Audio conversion error: {e}")
        return input_path


def _transcribe_with_gemini(path: str) -> str:
    """Transcribe audio using Google Gemini API."""
    if not _GEMINI_AVAILABLE:
        print("Gemini not available - please install google-generativeai")
        return ""
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in environment variables")
        return ""
    
    try:
        # Convert audio to WAV if needed
        converted_path = _convert_audio_to_wav(path)
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Upload audio file
        print(f"Uploading audio file: {converted_path}")
        audio_file = genai.upload_file(converted_path)
        
        # Use Gemini to transcribe
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = """Listen to this audio and transcribe exactly what is being said. 
Only return the transcribed text, nothing else. If you cannot understand the speech, return 'unclear'."""
        
        response = model.generate_content([prompt, audio_file])
        transcription = response.text.strip()
        
        # Clean up converted file if different from original
        if converted_path != path and os.path.exists(converted_path):
            try:
                os.remove(converted_path)
            except:
                pass
        
        print(f"Gemini transcription: {transcription}")
        return transcription
        
    except Exception as e:
        print(f"Gemini transcription error: {e}")
        return ""


def _extract_comprehensive_acoustic_features(path: str) -> Dict:
    """Extract basic acoustic features for emotion analysis."""
    if not _NUMPY_AVAILABLE:
        return {"available": False}
    
    try:
        import numpy as np
        # Basic energy analysis from raw audio
        import wave
        with wave.open(path, 'rb') as wf:
            frames = wf.readframes(wf.getnframes())
            audio_data = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
            
            # Normalize
            audio_data = audio_data / np.max(np.abs(audio_data)) if np.max(np.abs(audio_data)) > 0 else audio_data
            
            # Calculate basic features
            energy = float(np.mean(audio_data ** 2))
            energy_std = float(np.std(audio_data ** 2))
            
            return {
                "available": True,
                "energy": {"mean": energy, "std": energy_std},
                "basic_analysis": True
            }
    except Exception as e:
        return {"available": False, "error": str(e)}


def _analyze_acoustic_emotion(features: Dict) -> Dict:
    """Derive emotion from basic acoustic features."""
    if not features.get("available"):
        return {"label": "neutral", "confidence": 0.2, "factors": ["No acoustic data available - using text analysis only"]}
    
    factors = []
    scores = {"stressed": 0, "anxious": 0, "sad": 0, "calm": 0, "positive": 0, "neutral": 0}
    
    energy_data = features.get("energy", {})
    
    # Analyze energy patterns
    if energy_data.get("mean", 0) > 0.05:
        if energy_data.get("std", 0) > 0.02:  # High variability
            scores["stressed"] += 2
            scores["anxious"] += 1
            factors.append("High energy with significant variation (possible stress/agitation)")
        else:
            scores["positive"] += 1
            factors.append("Consistent high energy (possible positive emotion)")
    elif energy_data.get("mean", 0) < 0.01:
        scores["sad"] += 1
        scores["calm"] += 1
        factors.append("Low vocal energy (possible sadness or calmness)")
    else:
        scores["neutral"] += 1
        factors.append("Moderate energy levels")
    
    # Determine primary emotion from scores
    max_score = max(scores.values())
    if max_score == 0:
        return {"label": "neutral", "confidence": 0.5, "factors": factors or ["No strong acoustic indicators"]}
    
    label = max(scores, key=scores.get)
    # Confidence based on score strength and factor count
    confidence = min(0.85, 0.45 + (max_score * 0.10) + (len(factors) * 0.02))
    
    return {"label": label, "confidence": confidence, "factors": factors, "scores": scores}


def analyze_voice(file_path: str) -> Dict:
    """
    Comprehensive voice emotion analysis.
    Returns: {
        "label": str,
        "confidence": float,
        "transcription": str,
        "explanation": str,
        "acoustic_analysis": dict,
        "text_analysis": dict (if transcription available)
    }
    """
    if not os.path.exists(file_path):
        return {
            "label": "neutral",
            "confidence": 0.0,
            "transcription": "",
            "explanation": "Audio file not found",
            "acoustic_analysis": {},
            "text_analysis": {}
        }
    
    # Transcribe audio
    transcription = ""
    if _GEMINI_AVAILABLE:
        try:
            transcription = _transcribe_with_gemini(file_path)
        except Exception as e:
            print(f"Transcription failed: {e}")
            transcription = ""
    
    # Extract comprehensive acoustic features
    features = _extract_comprehensive_acoustic_features(file_path)
    acoustic_result = _analyze_acoustic_emotion(features)
    
    explanation_parts = []
    
    # Start with acoustic analysis
    label = acoustic_result["label"]
    confidence = acoustic_result["confidence"]
    
    explanation_parts.append(f"Acoustic emotion: '{label}' (confidence: {confidence:.2f})")
    explanation_parts.extend(acoustic_result.get("factors", []))
    
    text_analysis = {}
    # Combine with text emotion if transcription available
    if transcription and len(transcription.strip()) > 0:
        text_res = detect_emotion_text(transcription)
        text_analysis = text_res
        
        explanation_parts.append(f"Text emotion: '{text_res['label']}' (confidence: {text_res['confidence']:.2f})")
        
        # Weighted combination: 60% text, 40% acoustic (text usually more reliable)
        if text_res["confidence"] > 0.6:
            # High confidence text emotion - give it more weight
            combined_confidence = (text_res["confidence"] * 0.7) + (confidence * 0.3)
            
            # Check if emotions align
            if text_res["label"] == label:
                confidence = min(0.95, combined_confidence + 0.1)
                explanation_parts.append(f"✓ Acoustic and text emotions align, boosting confidence to {confidence:.2f}")
            else:
                # Emotions differ - prefer text but acknowledge acoustic
                label = text_res["label"]
                confidence = combined_confidence
                explanation_parts.append(f"⚠ Mixed signals: Text suggests '{text_res['label']}', acoustic suggests '{acoustic_result['label']}'")
                explanation_parts.append(f"Using text emotion with combined confidence: {confidence:.2f}")
        else:
            # Low confidence text - blend more evenly
            combined_confidence = (text_res["confidence"] * 0.5) + (confidence * 0.5)
            if text_res["confidence"] > confidence:
                label = text_res["label"]
            confidence = combined_confidence
            explanation_parts.append(f"Moderate confidence from both sources, combined: {confidence:.2f}")
        
        # Add concerns from text analysis
        if text_res.get("concerns"):
            explanation_parts.append(f"Concerns identified: {', '.join(text_res['concerns'])}")
    else:
        explanation_parts.append("No transcription available - relying on acoustic analysis only")
    
    return {
        "label": label,
        "confidence": float(confidence),
        "transcription": transcription,
        "explanation": " | ".join(explanation_parts),
        "acoustic_analysis": acoustic_result,
        "text_analysis": text_analysis
    }
