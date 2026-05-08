"""Session CRUD and dashboard stats endpoints."""

from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database import (
    get_all_sessions, get_session, get_filler_details,
    get_aggregate_filler_details,
)
from config import IDEAL_WPM_MIN, IDEAL_WPM_MAX
from utils.helpers import percentage_change

router = APIRouter()


@router.get("/")
async def list_sessions(limit: int = 50, offset: int = 0):
    """List all sessions, most recent first."""
    sessions = get_all_sessions()
    total = len(sessions)
    paginated = sessions[offset:offset + limit]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "sessions": paginated,
    }


@router.get("/stats")
async def dashboard_stats():
    """Aggregated stats for the Dashboard tab."""
    sessions = get_all_sessions()

    if not sessions:
        return {
            "total_sessions": 0,
            "sessions": [],
            "aggregate_fillers": [],
            "personal_bests": {},
        }

    total_sessions = len(sessions)
    latest = sessions[0]
    oldest = sessions[-1]

    # Compute filler rate for each session
    for s in sessions:
        duration_min = s["duration_seconds"] / 60 if s.get("duration_seconds") and s["duration_seconds"] > 0 else 1
        s["filler_rate"] = round(s["filler_count"] / duration_min, 1)

    # Improvement
    filler_improvement = None
    if total_sessions > 1:
        filler_improvement = percentage_change(
            max(oldest["filler_count"], 1),
            max(latest["filler_count"], 1),
        )

    # Personal bests
    all_wpm = [s["wpm"] for s in sessions if s.get("wpm")]
    all_fillers = [s["filler_count"] for s in sessions]
    all_vocab = [s["vocabulary_score"] for s in sessions if s.get("vocabulary_score")]

    personal_bests = {}
    if all_wpm:
        ideal_mid = (IDEAL_WPM_MIN + IDEAL_WPM_MAX) / 2
        personal_bests["best_wpm"] = min(all_wpm, key=lambda w: abs(w - ideal_mid))
    if all_fillers:
        personal_bests["fewest_fillers"] = min(all_fillers)
    if all_vocab:
        personal_bests["best_vocab"] = max(all_vocab)

    # Aggregate filler breakdown
    aggregate_fillers = get_aggregate_filler_details()

    return {
        "total_sessions": total_sessions,
        "latest_session": latest,
        "oldest_session": oldest,
        "filler_improvement_pct": filler_improvement,
        "personal_bests": personal_bests,
        "aggregate_fillers": aggregate_fillers,
        "sessions": sessions,  # All sessions for charting on iOS
    }


@router.get("/{session_id}")
async def get_session_detail(session_id: int):
    """Get a single session with its filler breakdown."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    filler_details = get_filler_details(session_id)
    filler_counts = {d["filler_word"]: d["count"] for d in filler_details}

    # Compute filler rate
    duration_min = session["duration_seconds"] / 60 if session.get("duration_seconds") and session["duration_seconds"] > 0 else 1
    filler_rate = round(session["filler_count"] / duration_min, 1)

    return {
        **session,
        "filler_details": filler_counts,
        "filler_rate": filler_rate,
    }
