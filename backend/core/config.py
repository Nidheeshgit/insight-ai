"""
INSIGHT AI — Configuration
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

BASE_DIR = Path(__file__).resolve().parent.parent

# Configurable data directory for persistent deployment (defaults to BASE_DIR)
data_dir_env = os.getenv("DATA_DIR")
DATA_DIR: Path = Path(data_dir_env.strip()).resolve() if data_dir_env and data_dir_env.strip() else BASE_DIR

STORAGE_DIR: Path = DATA_DIR / "storage"
LOGS_DIR: Path = DATA_DIR / "logs"

try:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
except OSError:
    pass

# AI / Groq
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# File upload limits
MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "50"))
ALLOWED_EXTENSIONS: set = {"csv", "xlsx", "xls"}

# Databases
DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR}/insight_ai_meta.db")
DUCKDB_PATH: str = os.getenv("DUCKDB_PATH", str(DATA_DIR / "duckdb_analytics.db"))

# CORS
CORS_ORIGINS: list = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://localhost:80",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]

# Authentication & Security
JWT_SECRET_KEY: str = os.getenv(
    "JWT_SECRET_KEY", "insight-ai-super-secret-jwt-key-change-in-production-2026"
)
JWT_ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
OTP_EXPIRE_MINUTES: int = 5
OTP_RESEND_COOLDOWN_SECONDS: int = 60
OTP_MAX_ATTEMPTS: int = 5

# Google OAuth
GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "")

# Email / SMTP
SMTP_HOST: str = os.getenv("SMTP_HOST", "")
SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
EMAIL_FROM: str = os.getenv("EMAIL_FROM", "no-reply@insightai.com")

# URLs
FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000")

# Cookies
COOKIE_SECURE: bool = os.getenv("COOKIE_SECURE", "false").lower() in ("true", "1")
COOKIE_SAMESITE: str = "lax"

MAX_TOOL_ITERATIONS: int = 6
MAX_SESSION_MESSAGES: int = 24
PREVIEW_ROWS: int = 20
