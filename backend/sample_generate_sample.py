"""
Generate a 30-60 second personalized TTS sample using the backend TTS module.
Usage: set `OPENAI_API_KEY` or `ELEVENLABS_API_KEY` in env, then:

    python backend/sample_generate_sample.py

This will save an MP3 into `backend/static/audio` and print the path.
"""
from tts.generate_audio import generate_tts

if __name__ == '__main__':
    # Longish sample message to target 30-60s depending on TTS voice speed
    message = (
        "I want you to take a moment to settle into a comfortable position. "
        "Close your eyes if that feels safe, and begin by taking a slow breath in. "
        "Hold it softly, and then release. As you breathe, notice the sensations in your body — "
        "the shoulders, the chest, the place where you feel tension. Continue breathing slowly and gently. "
        "For the next minute, focus only on the breath, letting thoughts come and go like clouds. "
        "When you are ready, open your eyes and bring your attention back."
    )
    try:
        res = generate_tts('Michael', 'calm', message, voice_style='calming')
        print('Generated:', res)
    except Exception as e:
        print('Error generating sample:', e)
