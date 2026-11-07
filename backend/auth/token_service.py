"""
INSIGHT AI — JWT and Refresh Token Management Service
"""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
import jwt
from sqlalchemy.orm import Session

from core.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
)
from database.models import RefreshTokenSession, User, utc_now
from core.logging_config import logger


def create_access_token(
    user_id: str,
    email: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create short-lived JWT access token."""
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    payload = {
        "sub": user_id,
        "email": email,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "type": "access",
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    """Verify and decode JWT access token."""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload
    except jwt.PyJWTError as e:
        logger.debug(f"JWT decode error: {e}")
        return None


def _hash_token(raw_token: str) -> str:
    """Cryptographically hash token for safe database storage."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_refresh_token_session(
    db: Session,
    user_id: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> str:
    """
    Generate cryptographically secure 64-char hex refresh token,
    store hashed session in database, return raw token to client.
    """
    import uuid
    raw_token = secrets.token_hex(32)
    token_hash = _hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    session = RefreshTokenSession(
        id=str(uuid.uuid4()),
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
        ip_address=ip_address,
        user_agent=user_agent,
        created_at=utc_now(),
    )
    db.add(session)
    db.commit()

    return raw_token


def rotate_refresh_token(
    db: Session,
    raw_token: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Tuple[User, str]:
    """
    Validate refresh token, revoke old session, create new session (rotation),
    and return user + new raw refresh token.
    Raises ValueError on invalid / expired / revoked token.
    """
    token_hash = _hash_token(raw_token)
    now = datetime.now(timezone.utc)

    session = (
        db.query(RefreshTokenSession)
        .filter(RefreshTokenSession.token_hash == token_hash)
        .first()
    )

    if not session:
        raise ValueError("Invalid refresh token session.")

    if session.revoked_at is not None:
        # Potential token reuse attack: revoke all user sessions
        db.query(RefreshTokenSession).filter(
            RefreshTokenSession.user_id == session.user_id
        ).update({"revoked_at": now})
        db.commit()
        raise ValueError("Compromised session detected. All sessions revoked.")

    # Check expiration (ensure tz-aware)
    session_exp = session.expires_at
    if session_exp.tzinfo is None:
        session_exp = session_exp.replace(tzinfo=timezone.utc)

    if session_exp < now:
        session.revoked_at = now
        db.commit()
        raise ValueError("Refresh token expired. Please sign in again.")

    # Revoke current token
    session.revoked_at = now

    # Get user
    user = db.query(User).filter(User.id == session.user_id).first()
    if not user:
        raise ValueError("User not found.")

    # Create new rotating refresh token
    new_raw_token = create_refresh_token_session(
        db, user.id, ip_address=ip_address, user_agent=user_agent
    )

    return user, new_raw_token


def revoke_refresh_token(db: Session, raw_token: str) -> bool:
    """Revoke a single refresh token session upon logout."""
    token_hash = _hash_token(raw_token)
    session = (
        db.query(RefreshTokenSession)
        .filter(RefreshTokenSession.token_hash == token_hash)
        .first()
    )
    if session and session.revoked_at is None:
        session.revoked_at = utc_now()
        db.commit()
        return True
    return False
