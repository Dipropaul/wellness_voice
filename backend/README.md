Wellness Companion API (backend)

Quick start

1. Create a Python virtualenv and install dependencies:

   python -m venv .venv; .\.venv\Scripts\Activate; pip install -r requirements.txt

2. Set environment variables for TTS providers if you want to use them:

   - `OPENAI_API_KEY` for OpenAI Text-to-Speech
   - `ELEVENLABS_API_KEY` for ElevenLabs

3. Run the API:

   uvicorn backend.main:app --reload --port 8000

Endpoints

- POST /analyze-voice : Upload an audio file (multipart/form-data). Returns {label, confidence, transcription}.
- POST /analyze-text : JSON {text}. Returns {label, confidence, explanation}.
- POST /generate-audio : JSON {name, emotion, message, voice_style, provider}. Returns saved file path.
- POST /interaction : JSON {name, emotion}. Returns a small script and generated audio.

Notes

- This scaffold includes simple heuristics and wrappers. For production-quality emotion detection and TTS, plug-in robust models and secure API keys.
- The `text_emotion` module uses a Hugging Face model when `transformers` is available; otherwise, it falls back to keyword heuristics.
