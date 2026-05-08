"""Speech outline CRUD endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from database import save_outline, get_all_outlines, get_outline, delete_outline
from utils.helpers import estimate_speaking_time

router = APIRouter()


class OutlineCreate(BaseModel):
    """Request body for creating a speech outline."""
    title: str
    opening: str = ""
    point1: str = ""
    point2: str = ""
    point3: str = ""
    conclusion: str = ""
    cta: str = ""


@router.get("/")
async def list_outlines():
    """List all speech outlines, most recent first."""
    outlines = get_all_outlines()

    # Enrich with word count and estimated time
    for outline in outlines:
        all_text = " ".join(filter(None, [
            outline.get("opening", ""),
            outline.get("point1", ""),
            outline.get("point2", ""),
            outline.get("point3", ""),
            outline.get("conclusion", ""),
            outline.get("cta", ""),
        ]))
        word_count = len(all_text.split()) if all_text.strip() else 0
        est = estimate_speaking_time(word_count)
        outline["word_count"] = word_count
        outline["estimated_time"] = est["formatted"]

    return {"outlines": outlines}


@router.post("/")
async def create_outline(request: OutlineCreate):
    """Create a new speech outline."""
    if not request.title.strip():
        raise HTTPException(status_code=400, detail="Title is required")

    outline_id = save_outline(
        request.title, request.opening, request.point1,
        request.point2, request.point3, request.conclusion, request.cta,
    )

    return {
        "id": outline_id,
        "title": request.title,
        "message": "Outline created successfully",
    }


@router.get("/{outline_id}")
async def get_outline_detail(outline_id: int):
    """Get a single outline by ID."""
    outline = get_outline(outline_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")

    # Add word count
    all_text = " ".join(filter(None, [
        outline.get("opening", ""),
        outline.get("point1", ""),
        outline.get("point2", ""),
        outline.get("point3", ""),
        outline.get("conclusion", ""),
        outline.get("cta", ""),
    ]))
    word_count = len(all_text.split()) if all_text.strip() else 0
    est = estimate_speaking_time(word_count)

    return {
        **outline,
        "word_count": word_count,
        "estimated_time": est["formatted"],
    }


@router.delete("/{outline_id}")
async def remove_outline(outline_id: int):
    """Delete an outline."""
    existing = get_outline(outline_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Outline not found")

    delete_outline(outline_id)
    return {"message": "Outline deleted successfully"}
