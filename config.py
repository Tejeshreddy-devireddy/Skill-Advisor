"""Configuration for Smart Skill and Career Advisor (SkillAdvisor)."""

from __future__ import annotations

import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    APP_NAME = "SkillAdvisor"
    APP_FULL_NAME = "Smart Skill and Career Advisor"
    DATABASE_URL = os.getenv("DATABASE_URL")
    if os.getenv("RENDER") and not DATABASE_URL:
        raise RuntimeError("Set DATABASE_URL before starting the hosted app.")
    ACCOUNTS_DATABASE = os.getenv("ACCOUNTS_DATABASE") or BASE_DIR / "instance" / "accounts.sqlite3"
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "").lower() in ("1", "true", "yes")
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB resume upload limit

    # Optional Gemini API key for enhanced AI chatbot replies
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    # Optional MySQL settings
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_NAME = os.getenv("DB_NAME", "smart_career_advisor")
    DB_USER = os.getenv("DB_USER", "career_app")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
