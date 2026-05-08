"""Configuration for the SpeakBetter Backend API."""

import os
from dotenv import load_dotenv

# Load secrets from .env file (if present)
load_dotenv()

# API Keys — set in .env file
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
CLAUDE_API_KEY = os.environ.get("CLAUDE_API_KEY", "")

# Database
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "speaking_app.db")

# Speech analysis thresholds
IDEAL_WPM_MIN = 120
IDEAL_WPM_MAX = 150
AVERAGE_WORD_LENGTH_SECONDS = 60  # used for estimated speaking time

# Filler words to detect
FILLER_WORDS = [
    "um", "uh", "like", "so", "you know", "basically",
    "actually", "right", "i mean",
]

# Meeting timer defaults (seconds)
GREEN_TIME = 300   # 5 minutes
YELLOW_TIME = 360  # 6 minutes
RED_TIME = 420     # 7 minutes

# App metadata
APP_TITLE = "SpeakBetter - Speaking Improvement & Toastmasters Companion"
APP_VERSION = "1.0.0"

# Server port — Render injects $PORT
PORT = int(os.environ.get("PORT", 8000))

# CORS — allowed origins for the iOS app
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
    "*",  # iOS apps don't send Origin headers, so this is safe
]

