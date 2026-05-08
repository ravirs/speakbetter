"""Speech analysis and transcription endpoints."""

import tempfile
import os
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from datetime import datetime

from services.transcription_service import transcribe_audio
from services.speech_analyzer import (
    analyze_speech, highlight_fillers_in_text,
    get_wpm_assessment, get_filler_rate_assessment,
)
from database import create_session, insert_filler_details

router = APIRouter()


class TextAnalyzeRequest(BaseModel):
    """Request body for text-only speech analysis."""
    text: str
    duration_seconds: float = 300.0
    notes: str = ""


class AnalysisResponse(BaseModel):
    """Full speech analysis response."""
    session_id: int
    total_words: int
    duration_seconds: float
    duration_minutes: float
    filler_counts: dict
    total_fillers: int
    filler_rate: float
    wpm: float
    vocabulary_score: float
    pauses: dict
    overall_score: float
    wpm_assessment: str
    filler_assessment: str
    transcription: str
    highlighted_segments: list


@router.post("/transcribe")
async def transcribe(
    audio: UploadFile = File(...),
):
    """Transcribe an audio file using Whisper (or mock)."""
    audio_bytes = await audio.read()
    result = transcribe_audio(audio_bytes, audio.filename or "audio.wav")

    if not result["success"]:
        raise HTTPException(status_code=500, detail="Transcription failed")

    return {
        "text": result["text"],
        "duration_seconds": result["duration_seconds"],
        "method": result["method"],
    }


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_audio(
    audio: UploadFile = File(...),
    notes: str = Form(""),
):
    """Upload audio → transcribe → analyze → save session → return results."""
    audio_bytes = await audio.read()
    result = transcribe_audio(audio_bytes, audio.filename or "audio.wav")

    if not result["success"]:
        raise HTTPException(status_code=500, detail="Transcription failed")

    transcription = result["text"]
    duration = result["duration_seconds"]

    # Run analysis
    analysis = analyze_speech(transcription, duration)

    # Save to database
    session_id = create_session(
        date=datetime.now().strftime("%Y-%m-%d"),
        duration_seconds=duration,
        audio_filename=audio.filename or "audio.wav",
        transcription=transcription,
        filler_count=analysis["total_fillers"],
        wpm=analysis["wpm"],
        vocabulary_score=analysis["vocabulary_score"],
        notes=notes,
    )
    insert_filler_details(session_id, analysis["filler_counts"])

    # Build highlighted segments
    segments = highlight_fillers_in_text(transcription)
    highlighted = [{"text": seg[0], "is_filler": seg[1]} for seg in segments]

    return AnalysisResponse(
        session_id=session_id,
        total_words=analysis["total_words"],
        duration_seconds=analysis["duration_seconds"],
        duration_minutes=analysis["duration_minutes"],
        filler_counts=analysis["filler_counts"],
        total_fillers=analysis["total_fillers"],
        filler_rate=analysis["filler_rate"],
        wpm=analysis["wpm"],
        vocabulary_score=analysis["vocabulary_score"],
        pauses=analysis["pauses"],
        overall_score=analysis["overall_score"],
        wpm_assessment=get_wpm_assessment(analysis["wpm"]),
        filler_assessment=get_filler_rate_assessment(analysis["filler_rate"]),
        transcription=transcription,
        highlighted_segments=highlighted,
    )


@router.post("/analyze-text", response_model=AnalysisResponse)
async def analyze_text(request: TextAnalyzeRequest):
    """Analyze speech from pasted text (no audio upload)."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    analysis = analyze_speech(request.text, request.duration_seconds)

    session_id = create_session(
        date=datetime.now().strftime("%Y-%m-%d"),
        duration_seconds=request.duration_seconds,
        audio_filename="text_input",
        transcription=request.text,
        filler_count=analysis["total_fillers"],
        wpm=analysis["wpm"],
        vocabulary_score=analysis["vocabulary_score"],
        notes=request.notes or "Analyzed from pasted text",
    )
    insert_filler_details(session_id, analysis["filler_counts"])

    segments = highlight_fillers_in_text(request.text)
    highlighted = [{"text": seg[0], "is_filler": seg[1]} for seg in segments]

    return AnalysisResponse(
        session_id=session_id,
        total_words=analysis["total_words"],
        duration_seconds=analysis["duration_seconds"],
        duration_minutes=analysis["duration_minutes"],
        filler_counts=analysis["filler_counts"],
        total_fillers=analysis["total_fillers"],
        filler_rate=analysis["filler_rate"],
        wpm=analysis["wpm"],
        vocabulary_score=analysis["vocabulary_score"],
        pauses=analysis["pauses"],
        overall_score=analysis["overall_score"],
        wpm_assessment=get_wpm_assessment(analysis["wpm"]),
        filler_assessment=get_filler_rate_assessment(analysis["filler_rate"]),
        transcription=request.text,
        highlighted_segments=highlighted,
    )
