"""Utility helpers for the Speaking Improvement App."""

from datetime import datetime


def format_duration(seconds):
    """Format seconds into MM:SS or HH:MM:SS string."""
    if seconds is None or seconds <= 0:
        return "0:00"
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def estimate_speaking_time(word_count, wpm=140):
    """Estimate speaking time from word count.

    Args:
        word_count: Number of words.
        wpm: Assumed words per minute (default 140).

    Returns:
        dict with minutes, seconds, and formatted string.
    """
    if word_count <= 0:
        return {"minutes": 0, "seconds": 0, "formatted": "0:00"}
    total_seconds = (word_count / wpm) * 60
    minutes = int(total_seconds // 60)
    seconds = int(total_seconds % 60)
    return {
        "minutes": minutes,
        "seconds": seconds,
        "formatted": f"{minutes}:{seconds:02d}",
    }


def format_date(date_str):
    """Format a date string for display."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%B %d, %Y")
    except (ValueError, TypeError):
        return date_str or "Unknown"


def percentage_change(old_val, new_val):
    """Calculate percentage change between two values."""
    if old_val == 0:
        return 0
    return round(((new_val - old_val) / old_val) * 100, 1)


def get_color_for_time(elapsed_seconds, green_time, yellow_time, red_time):
    """Return a color based on elapsed time and thresholds."""
    if elapsed_seconds < green_time:
        return "white"
    elif elapsed_seconds < yellow_time:
        return "green"
    elif elapsed_seconds < red_time:
        return "orange"
    else:
        return "red"


def get_score_color(score):
    """Return a color string based on score value (0-100)."""
    if score >= 85:
        return "green"
    elif score >= 70:
        return "blue"
    elif score >= 50:
        return "orange"
    else:
        return "red"


def truncate_text(text, max_length=100):
    """Truncate text to max_length with ellipsis."""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
