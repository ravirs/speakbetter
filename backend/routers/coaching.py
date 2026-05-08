"""AI coaching feedback endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from database import get_session, get_filler_details
from services.ai_coach import get_coaching_feedback
from services.speech_analyzer import compute_overall_score

router = APIRouter()


class QuickCoachRequest(BaseModel):
    """Direct coaching request with raw analysis data."""
    filler_rate: float
    wpm: float
    vocabulary_score: float
    filler_counts: dict = {}


@router.post("/{session_id}")
async def coaching_for_session(session_id: int):
    """Generate coaching feedback for a specific session."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    filler_details = get_filler_details(session_id)
    filler_counts = {d["filler_word"]: d["count"] for d in filler_details}

    duration_min = session["duration_seconds"] / 60 if session.get("duration_seconds") and session["duration_seconds"] > 0 else 1
    filler_rate = round(session["filler_count"] / duration_min, 1)

    analysis = {
        "filler_counts": filler_counts,
        "total_fillers": session["filler_count"],
        "filler_rate": filler_rate,
        "wpm": session["wpm"],
        "vocabulary_score": session["vocabulary_score"],
        "overall_score": compute_overall_score(
            filler_rate, session["wpm"], session["vocabulary_score"]
        ),
    }

    feedback = get_coaching_feedback(analysis)
    return feedback


@router.post("/quick")
async def quick_coaching(request: QuickCoachRequest):
    """Get coaching feedback from raw analysis data (no saved session needed)."""
    overall = compute_overall_score(
        request.filler_rate, request.wpm, request.vocabulary_score
    )

    analysis = {
        "filler_counts": request.filler_counts,
        "total_fillers": sum(request.filler_counts.values()),
        "filler_rate": request.filler_rate,
        "wpm": request.wpm,
        "vocabulary_score": request.vocabulary_score,
        "overall_score": overall,
    }

    feedback = get_coaching_feedback(analysis)
    return feedback
