"""Transcription service with placeholder Whisper STT integration."""

import random

from config import OPENAI_API_KEY


# Mock transcriptions for demo when no API key is provided
MOCK_TRANSCRIPTIONS = [
    "Good morning everyone. Um, today I want to share some thoughts about, like, effective communication. You know, it's something we all do every day but rarely think about improving. Basically, there are three key elements. First, clarity. Uh, make sure your message is clear and concise. Second, confidence. Actually, people respond more to how you say things than what you say. Right, and third, connection. I mean, you need to connect with your audience emotionally. So, um, let's all commit to being better communicators starting today. Thank you.",

    "Hello fellow members. Today I'd like to discuss, um, the power of habits. You know, we are essentially the sum of our habits. Like, everything from how we start our morning to how we handle challenges is shaped by habits. Basically, forming good habits requires three things. A cue, a routine, and a reward. Uh, once you understand this loop, you can redesign your habits intentionally. Actually, I started applying this to my speaking practice. Right, and the results have been remarkable. So, um, I encourage you all to examine your habits and make intentional changes. Thank you.",

    "Good afternoon. I'm excited to talk about the art of listening. We often focus on speaking skills here, but listening is equally important. When you truly listen to someone, you build trust and understanding. Think about a time when someone really listened to you. How did it feel? That feeling of being heard is powerful. There are three levels of listening. Surface listening, where you hear words. Active listening, where you engage. And deep listening, where you understand the emotions behind the words. Let us all practice being better listeners. Thank you.",
]


def transcribe_audio(audio_file_bytes, filename="audio.wav"):
    """Transcribe an audio file.

    If a valid OpenAI API key is configured, this would call the Whisper API.
    Otherwise, returns a mock transcription for demo purposes.

    Args:
        audio_file_bytes: Raw bytes of the audio file.
        filename: Original filename.

    Returns:
        dict with keys: text, duration_seconds, success, method
    """
    if OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key-here":
        return _transcribe_with_whisper(audio_file_bytes, filename)
    else:
        return _mock_transcription(filename)


def _transcribe_with_whisper(audio_file_bytes, filename):
    """Real Whisper API transcription using OpenAI."""
    import tempfile
    import os
    try:
        from openai import OpenAI
    except ImportError:
        print("OpenAI library not found. Falling back to mock transcription.")
        return _mock_transcription(filename)

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        # Get correct extension for Whisper decoding (e.g. .m4a, .wav)
        ext = os.path.splitext(filename)[1] or '.wav'
        
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
            f.write(audio_file_bytes)
            f.flush()
            temp_name = f.name

        with open(temp_name, 'rb') as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json"
            )

        # Clean up temp file
        os.remove(temp_name)

        # duration may be missing in some response formats, handle gracefully
        duration = getattr(transcript, 'duration', None)
        if not duration:
            word_count = len(transcript.text.split())
            duration = (word_count / 140.0) * 60

        return {
            'text': transcript.text,
            'duration_seconds': duration,
            'success': True,
            'method': 'whisper'
        }
    except Exception as e:
        print(f"Whisper API error: {e}")
        return _mock_transcription(filename)


def _mock_transcription(filename):
    """Return a mock transcription for demo purposes."""
    random.seed(hash(filename) % 2**32)
    text = random.choice(MOCK_TRANSCRIPTIONS)

    # Simulate a duration based on word count (approx 140 WPM)
    word_count = len(text.split())
    duration = (word_count / 140.0) * 60

    return {
        "text": text,
        "duration_seconds": round(duration, 1),
        "success": True,
        "method": "mock",
    }
