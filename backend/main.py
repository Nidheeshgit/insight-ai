"""
INSIGHT AI — FastAPI Application Entry Point
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from core.config import CORS_ORIGINS, STORAGE_DIR, LOGS_DIR
from core.logging_config import logger
from database.models import Base, engine

from auth.routes import router as auth_router
from routes.upload import router as upload_router
from routes.analysis import router as analysis_router
from routes.quality import router as quality_router
from routes.anomaly import router as anomaly_router
from routes.visualization import router as viz_router
from routes.sql import router as sql_router

# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="INSIGHT AI API",
    description="Production AI-powered Data Analyst with Enterprise Authentication — FastAPI backend",
    version="2.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup ───────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    try:
        STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    # Ensure database tables exist
    Base.metadata.create_all(engine)
    logger.info("🚀 INSIGHT AI backend with Auth initialized")
    logger.info(f"Storage: {STORAGE_DIR}")

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(auth_router,     prefix="/api")
app.include_router(upload_router,   prefix="/api", tags=["Datasets"])
app.include_router(analysis_router, prefix="/api", tags=["Analysis"])
app.include_router(quality_router,  prefix="/api", tags=["Quality"])
app.include_router(anomaly_router,  prefix="/api", tags=["Anomaly"])
app.include_router(viz_router,      prefix="/api", tags=["Visualization"])
app.include_router(sql_router,      prefix="/api", tags=["SQL"])

# ── Health / Info ─────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {"app": "INSIGHT AI", "version": "2.1.0", "status": "running"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy", "service": "INSIGHT AI Backend", "auth": "enabled"}


@app.get("/api/info", tags=["Health"])
def api_info():
    from core.config import GROQ_MODEL
    return {
        "app":     "INSIGHT AI",
        "version": "2.1.0",
        "model":   GROQ_MODEL,
        "auth_methods": ["Google OAuth 2.0", "Email OTP (6-digit)", "Email & Password"],
        "endpoints": [
            "POST /api/auth/signup",
            "POST /api/auth/login",
            "POST /api/auth/google",
            "POST /api/auth/send-otp",
            "POST /api/auth/verify-otp",
            "POST /api/auth/resend-otp",
            "POST /api/auth/forgot-password",
            "POST /api/auth/reset-password",
            "POST /api/auth/refresh",
            "POST /api/auth/logout",
            "GET  /api/auth/me",
            "POST /api/upload",
            "GET  /api/datasets",
            "GET  /api/datasets/{id}",
            "GET  /api/datasets/{id}/preview",
            "DELETE /api/datasets/{id}",
            "POST /api/analyze",
            "POST /api/analyze/stream",
            "GET  /api/analysis/history",
            "GET  /api/quality/{id}",
            "POST /api/anomaly/detect",
            "POST /api/visualize",
            "GET  /api/visualize/columns/{id}",
            "POST /api/sql/generate",
            "POST /api/sql/execute",
            "POST /api/sql/validate",
        ],
    }
