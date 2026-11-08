"""
INSIGHT AI — SQLAlchemy Models & Database Engine
"""
from datetime import datetime, timezone
from sqlalchemy import (
    create_engine, Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker, relationship
from pathlib import Path
from sqlalchemy.engine.url import make_url
from core.config import DATABASE_URL

# Ensure SQLite parent directory exists before engine initialization
if "sqlite" in DATABASE_URL:
    try:
        _db_url = make_url(DATABASE_URL)
        if _db_url.database and _db_url.database != ":memory:":
            Path(_db_url.database).parent.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    google_id = Column(String(255), unique=True, index=True, nullable=True)
    email_verified = Column(Boolean, default=False, nullable=False)
    profile_picture = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    sessions = relationship("RefreshTokenSession", back_populates="user", cascade="all, delete-orphan")
    datasets = relationship("DatasetRecord", back_populates="owner", cascade="all, delete-orphan")
    analyses = relationship("AnalysisRecord", back_populates="user", cascade="all, delete-orphan")


class OTPVerification(Base):
    __tablename__ = "otp_verifications"

    id = Column(String, primary_key=True)
    email = Column(String(255), index=True, nullable=False)
    otp_hash = Column(String(255), nullable=False)
    purpose = Column(String(50), nullable=False)  # 'signup', 'login', 'password_reset'
    expires_at = Column(DateTime(timezone=True), nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
    max_attempts = Column(Integer, default=5, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    __table_args__ = (
        Index("idx_otp_email_purpose", "email", "purpose"),
    )


class RefreshTokenSession(Base):
    __tablename__ = "refresh_tokens"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    token_hash = Column(String(255), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="sessions")


class DatasetRecord(Base):
    __tablename__ = "datasets"

    dataset_id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True)
    filename = Column(String, nullable=False)
    rows = Column(Integer, nullable=False)
    columns = Column(Integer, nullable=False)
    column_names = Column(Text, nullable=False)   # JSON list
    column_types = Column(Text, nullable=False)   # JSON dict
    file_size = Column(Integer, nullable=False)
    missing_values = Column(Integer, default=0)
    duplicate_rows = Column(Integer, default=0)
    quality_score = Column(Float, default=100.0)
    session_id = Column(String, nullable=True)
    upload_time = Column(String, nullable=False)

    owner = relationship("User", back_populates="datasets")


class AnalysisRecord(Base):
    __tablename__ = "analysis_history"

    analysis_id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True)
    dataset_id = Column(String, nullable=False)
    session_id = Column(String, nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    chart = Column(Text, nullable=True)
    key_findings = Column(Text, nullable=True)   # JSON list
    analysis_type = Column(String, default="general")
    timestamp = Column(String, nullable=False)

    user = relationship("User", back_populates="analyses")


# Create tables
Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
