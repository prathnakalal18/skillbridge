import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Base configuration for SkillBridge."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "skillbridge-dev-secret-change-in-production-2026")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'skillbridge.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Directories
    UPLOAD_FOLDER = str(BASE_DIR / "uploads")
    PROFILE_UPLOAD_FOLDER = str(BASE_DIR / "static" / "images" / "avatars")
    REPORT_FOLDER = str(BASE_DIR / "reports")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB upload limit
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "docx"}
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    # Session & Cookie Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True

    # Flask-Mail configuration (defaults to safe console/log mode if SMTP not configured)
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "true").lower() == "true"
    MAIL_USE_SSL = os.environ.get("MAIL_USE_SSL", "false").lower() == "true"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get(
        "MAIL_DEFAULT_SENDER", "SkillBridge <noreply@skillbridge.local>"
    )
    MAIL_SUPPRESS_SEND = os.environ.get("MAIL_SUPPRESS_SEND", "true").lower() == "true"

    # Reminder scheduler toggle
    ENABLE_SCHEDULER = os.environ.get("ENABLE_SCHEDULER", "true").lower() == "true"
    REMINDER_CHECK_INTERVAL_MINUTES = int(os.environ.get("REMINDER_CHECK_INTERVAL_MINUTES", 60))

    # Optional heavy ML model toggle (auto-detected if sentence-transformers is installed)
    USE_SENTENCE_TRANSFORMERS = os.environ.get("USE_SENTENCE_TRANSFORMERS", "auto").lower()
    SENTENCE_TRANSFORMER_MODEL = os.environ.get("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")

    # Ensure required folders exist
    for _dir in (BASE_DIR / "instance", BASE_DIR / "uploads", BASE_DIR / "reports", BASE_DIR / "static" / "images" / "avatars"):
        _dir.mkdir(parents=True, exist_ok=True)
