"""Speech analysis engine: filler words, WPM, pauses, vocabulary."""

import re
from collections import Counter

from config import FILLER_WORDS, IDEAL_WPM_MIN, IDEAL_WPM_MAX


def analyze_speech(transcription_text, duration_seconds):
    """Run full analysis on a transcription.

    Args:
        transcription_text: The speech transcription string.
        duration_seconds: Duration of the speech in seconds.

    Returns:
        dict with analysis results.
    """
    text = transcription_text.strip()
    words = text.split()
    total_words = len(words)
    duration_minutes = duration_seconds / 60.0 if duration_seconds > 0 else 1

    # Filler word detection
    filler_counts = detect_fillers(text)
    total_fillers = sum(filler_counts.values())
    filler_rate = round(total_fillers / duration_minutes, 1) if duration_minutes > 0 else 0

    # WPM calculation
    wpm = round(total_words / duration_minutes, 1) if duration_minutes > 0 else 0

    # Vocabulary variety
    vocab_score = vocabulary_variety(text)

    # Pause analysis (simulated)
    pauses = estimate_pauses(text, duration_seconds)

    # Overall score (composite)
    overall_score = compute_overall_score(filler_rate, wpm, vocab_score)

    return {
        "total_words": total_words,
        "duration_seconds": duration_seconds,
        "duration_minutes": round(duration_minutes, 2),
        "filler_counts": filler_counts,
        "total_fillers": total_fillers,
        "filler_rate": filler_rate,
        "wpm": wpm,
        "vocabulary_score": round(vocab_score, 3),
        "pauses": pauses,
        "overall_score": overall_score,
    }


def detect_fillers(text):
    """Detect and count filler words in text.

    Handles multi-word fillers like 'you know' and 'i mean'.
    """
    lower_text = text.lower()
    counts = {}

    # Process multi-word fillers first (to avoid double-counting)
    multi_word = [fw for fw in FILLER_WORDS if " " in fw]
    single_word = [fw for fw in FILLER_WORDS if " " not in fw]

    for filler in multi_word:
        pattern = r'\b' + re.escape(filler) + r'\b'
        matches = re.findall(pattern, lower_text, re.IGNORECASE)
        count = len(matches)
        if count > 0:
            counts[filler] = count
            # Remove matches to avoid double-counting individual words
            lower_text = re.sub(pattern, '', lower_text, flags=re.IGNORECASE)

    for filler in single_word:
        pattern = r'\b' + re.escape(filler) + r'\b'
        matches = re.findall(pattern, lower_text, re.IGNORECASE)
        count = len(matches)
        if count > 0:
            counts[filler] = count

    return counts


def vocabulary_variety(text):
    """Calculate vocabulary variety: unique words / total words.

    Returns a ratio between 0 and 1. Higher is better.
    """
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    if not words:
        return 0.0
    unique = set(words)
    return len(unique) / len(words)


def estimate_pauses(text, duration_seconds):
    """Estimate pauses in the speech (simulated based on sentence structure).

    In a real implementation, this would analyze audio silence segments.
    Here we estimate based on punctuation and sentence breaks.
    """
    sentences = re.split(r'[.!?]+', text)
    sentence_count = len([s for s in sentences if s.strip()])
    comma_count = text.count(',')

    # Estimate natural pauses
    natural_pauses = sentence_count + comma_count
    estimated_pause_time = natural_pauses * 0.8  # ~0.8s per natural pause

    # Estimate if there are long pauses (simulated)
    words = text.split()
    speaking_time = len(words) * 0.4  # avg 0.4s per word
    remaining_time = max(0, duration_seconds - speaking_time)

    long_pauses = max(0, int(remaining_time / 3))  # pauses > 3 seconds

    return {
        "estimated_natural_pauses": natural_pauses,
        "estimated_pause_time_seconds": round(estimated_pause_time, 1),
        "estimated_long_pauses": long_pauses,
        "note": "Pause analysis is estimated from text structure. Upload audio for precise analysis.",
    }


def compute_overall_score(filler_rate, wpm, vocab_score):
    """Compute an overall speaking score from 0-100.

    Weights:
    - Filler rate: 40% (lower is better)
    - WPM: 30% (closer to ideal range is better)
    - Vocabulary: 30% (higher is better)
    """
    # Filler score: 0 fillers/min = 100, 10+ fillers/min = 0
    filler_score = max(0, 100 - (filler_rate * 10))

    # WPM score: ideal range gets 100, penalty for deviation
    if IDEAL_WPM_MIN <= wpm <= IDEAL_WPM_MAX:
        wpm_score = 100
    elif wpm < IDEAL_WPM_MIN:
        deviation = IDEAL_WPM_MIN - wpm
        wpm_score = max(0, 100 - (deviation * 1.5))
    else:
        deviation = wpm - IDEAL_WPM_MAX
        wpm_score = max(0, 100 - (deviation * 1.5))

    # Vocabulary score: 0.7+ = 100, scaled below that
    vocab_pct = min(100, (vocab_score / 0.7) * 100)

    overall = (filler_score * 0.4) + (wpm_score * 0.3) + (vocab_pct * 0.3)
    return round(overall, 1)


def highlight_fillers_in_text(text):
    """Return text with filler words wrapped in markers for highlighting.

    Returns list of tuples: (text_segment, is_filler)
    """
    lower_text = text.lower()
    segments = []
    position = 0

    # Build a list of all filler positions
    filler_positions = []

    for filler in sorted(FILLER_WORDS, key=len, reverse=True):
        pattern = r'\b' + re.escape(filler) + r'\b'
        for match in re.finditer(pattern, lower_text, re.IGNORECASE):
            # Check for overlap with already found fillers
            start, end = match.start(), match.end()
            overlaps = False
            for s, e, _ in filler_positions:
                if start < e and end > s:
                    overlaps = True
                    break
            if not overlaps:
                filler_positions.append((start, end, filler))

    # Sort by position
    filler_positions.sort(key=lambda x: x[0])

    # Build segments
    for start, end, filler in filler_positions:
        if start > position:
            segments.append((text[position:start], False))
        segments.append((text[start:end], True))
        position = end

    if position < len(text):
        segments.append((text[position:], False))

    return segments


def get_wpm_assessment(wpm):
    """Return a human-readable assessment of speaking pace."""
    if wpm < 100:
        return "Too slow - may lose audience attention"
    elif wpm < IDEAL_WPM_MIN:
        return "Slightly slow - consider picking up the pace slightly"
    elif wpm <= IDEAL_WPM_MAX:
        return "Ideal pace - well within the optimal range"
    elif wpm <= 170:
        return "Slightly fast - try to slow down a bit"
    else:
        return "Too fast - audience may struggle to follow"


def get_filler_rate_assessment(filler_rate):
    """Return assessment of filler word usage."""
    if filler_rate == 0:
        return "Excellent - no filler words detected"
    elif filler_rate <= 2:
        return "Good - minimal filler words"
    elif filler_rate <= 5:
        return "Average - noticeable filler words"
    elif filler_rate <= 10:
        return "Needs improvement - frequent filler words"
    else:
        return "Significant issue - very frequent filler words"
