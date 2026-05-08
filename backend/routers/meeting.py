"""Meeting companion endpoints — table topics, roles, timer config."""

import random

from fastapi import APIRouter, Query

from services.pathways_data import TABLE_TOPICS, MEETING_ROLES
from config import GREEN_TIME, YELLOW_TIME, RED_TIME

router = APIRouter()


@router.get("/topics")
async def get_topics(
    random_one: bool = Query(False, alias="random", description="Return a single random topic"),
):
    """Get table topics. Use ?random=true for a single random topic."""
    if random_one:
        topic = random.choice(TABLE_TOPICS)
        return {"topic": topic}

    return {"topics": TABLE_TOPICS, "total": len(TABLE_TOPICS)}


@router.get("/roles")
async def get_roles():
    """Get all meeting roles with descriptions."""
    return {"roles": MEETING_ROLES}


@router.get("/timer-config")
async def get_timer_config():
    """Get default timer configuration (green/yellow/red thresholds)."""
    return {
        "green_seconds": GREEN_TIME,
        "yellow_seconds": YELLOW_TIME,
        "red_seconds": RED_TIME,
        "green_minutes": GREEN_TIME // 60,
        "yellow_minutes": YELLOW_TIME // 60,
        "red_minutes": RED_TIME // 60,
    }
