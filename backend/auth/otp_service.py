"""
INSIGHT AI — Cryptographic OTP Verification Service
"""
import uuid
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from core.config import (
    OTP_EXPIRE_MINUTES,
    OTP_RESEND_COOLDOWN_SECONDS,
    OTP_MAX_ATTEMPTS,
    JWT_SECRET_KEY,
)
from database.models import OTPVerification, utc_now
from core.logging_config import logger


def _hash_otp(email: str, otp: str) -> str:
    """Hash OTP using SHA-256 combined with email and secret salt."""
    salt = JWT_SECRET_KEY[:16]
    payload = f"{email.lower().strip()}:{otp.strip()}:{salt}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def generate_and_save_otp(
    db: Session,
    email: str,
    purpose: str = "login",
) -> Tuple[str, int]:
    """
    Generate cryptographically secure 6-digit OTP, check resend cooldown,
    store hashed record, and return (raw_otp, remaining_cooldown_seconds).
    Raises ValueError if resend cooldown is active.
    """
    clean_email = email.lower().strip()
    now = datetime.now(timezone.utc)

    # Check cooldown against the most recent OTP for this email & purpose
    recent_otp = (
        db.query(OTPVerification)
        .filter(
            OTPVerification.email == clean_email,
            OTPVerification.purpose == purpose,
            OTPVerification.used.is_(False),
        )
        .order_by(OTPVerification.created_at.desc())
        .first()
    )

    if recent_otp:
        created_at = recent_otp.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        elapsed = (now - created_at).total_seconds()
        if elapsed < OTP_RESEND_COOLDOWN_SECONDS:
            cooldown_left = int(OTP_RESEND_COOLDOWN_SECONDS - elapsed)
            raise ValueError(
                f"Please wait {cooldown_left} seconds before requesting another code."
            )

    # Invalidate previous unused OTPs for this email & purpose
    db.query(OTPVerification).filter(
        OTPVerification.email == clean_email,
        OTPVerification.purpose == purpose,
        OTPVerification.used.is_(False),
    ).update({"used": True})

    # Generate 6-digit code
    raw_otp = f"{secrets.randbelow(900000) + 100000:06d}"
    otp_hash = _hash_otp(clean_email, raw_otp)
    expires_at = now + timedelta(minutes=OTP_EXPIRE_MINUTES)

    record = OTPVerification(
        id=str(uuid.uuid4()),
        email=clean_email,
        otp_hash=otp_hash,
        purpose=purpose,
        expires_at=expires_at,
        attempts=0,
        max_attempts=OTP_MAX_ATTEMPTS,
        used=False,
        created_at=utc_now(),
    )
    db.add(record)
    db.commit()

    logger.info(f"Generated new {purpose} OTP for {clean_email[:3]}***@{clean_email.split('@')[-1]}")
    return raw_otp, OTP_RESEND_COOLDOWN_SECONDS


def verify_otp(
    db: Session,
    email: str,
    raw_otp: str,
    purpose: str = "login",
) -> bool:
    """
    Verify OTP with constant-time comparison, increment attempt counter,
    invalidate upon success, and block if expired or attempt limit exceeded.
    Raises ValueError on failure with generic security message.
    """
    clean_email = email.lower().strip()
    now = datetime.now(timezone.utc)
    expected_hash = _hash_otp(clean_email, raw_otp)

    record = (
        db.query(OTPVerification)
        .filter(
            OTPVerification.email == clean_email,
            OTPVerification.purpose == purpose,
            OTPVerification.used.is_(False),
        )
        .order_by(OTPVerification.created_at.desc())
        .first()
    )

    if not record:
        raise ValueError("Invalid verification code. Please request a new one.")

    # Check attempt limit
    if record.attempts >= record.max_attempts:
        record.used = True
        db.commit()
        raise ValueError("Too many failed attempts. This code has been invalidated.")

    # Check expiration
    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)

    if exp < now:
        record.used = True
        db.commit()
        raise ValueError("Verification code has expired. Please request a new one.")

    # Increment attempts
    record.attempts += 1

    # Constant-time comparison
    if not secrets.compare_digest(record.otp_hash, expected_hash):
        remaining = record.max_attempts - record.attempts
        db.commit()
        if remaining > 0:
            raise ValueError(f"Incorrect code. {remaining} attempt(s) remaining.")
        else:
            record.used = True
            db.commit()
            raise ValueError("Too many failed attempts. Code has been invalidated.")

    # Mark as used (prevents replay)
    record.used = True
    db.commit()
    logger.info(f"Successfully verified OTP for {clean_email[:3]}***@{clean_email.split('@')[-1]} ({purpose})")
    return True
