"""SpeakBetter — FastAPI Backend Server.

Entry point for the REST API that powers the iOS app.
Run with: uvicorn main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import APP_TITLE, APP_VERSION, CORS_ORIGINS
from database import init_db, seed_demo_data
from routers import speech, sessions, coaching, pathways, outlines, meeting


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_db()
    seed_demo_data()
    yield


app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="REST API for the SpeakBetter iOS app — speech analysis, "
                "AI coaching, Toastmasters Pathways tracking, and meeting tools.",
    lifespan=lifespan,
)

# CORS — allow iOS app to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(speech.router, prefix="/api/speech", tags=["Speech Analysis"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["Sessions"])
app.include_router(coaching.router, prefix="/api/coaching", tags=["AI Coaching"])
app.include_router(pathways.router, prefix="/api/pathways", tags=["Pathways"])
app.include_router(outlines.router, prefix="/api/outlines", tags=["Speech Outlines"])
app.include_router(meeting.router, prefix="/api/meeting", tags=["Meeting Companion"])


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "app": APP_TITLE,
        "version": APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }
