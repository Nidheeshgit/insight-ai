"""
INSIGHT AI — Core Authentication Service
Coordinates user lifecycles, OAuth, OTP verification, and session state.
"""
import uuid
from datetime import datetime, timezone
from typing import Optional, Tuple
from fastapi import Response, Request
from sqlalchemy.orm import Session

from database.models import User, utc_now
from auth.password_service import (
    hash_password,
    verify_password,
    validate_password_strength,
)
from auth.token_service import (
    create_access_token,
    create_refresh_token_session,
    rotate_refresh_token,
    revoke_refresh_token,
)
from auth.otp_service import generate_and_save_otp, verify_otp
from auth.email_service import send_otp_email
from auth.google_oauth import verify_google_id_token
from core.config import (
    COOKIE_SECURE,
    COOKIE_SAMESITE,
    REFRESH_TOKEN_EXPIRE_DAYS,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from schemas.auth_schemas import (
    SignupRequest,
    LoginRequest,
    GoogleAuthRequest,
    ResetPasswordRequest,
    UserResponse,
)
from core.logging_config import logger


def set_auth_cookies(response: Response, access_token: str, refresh_token: str):
    """
    Set secure HttpOnly cookies for access and refresh tokens.
    """
    # Access token cookie (30 min)
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/",
    )
    # Refresh token cookie (7 days)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/api/auth",
    )


def clear_auth_cookies(response: Response):
    """Clear session cookies upon logout."""
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/api/auth")


class AuthService:

    @staticmethod
    def register_user(
        db: Session, request: SignupRequest
    ) -> Tuple[User, str]:
        """
        Register user with email and password.
        Generates and dispatches email verification OTP.
        """
        clean_email = request.email.lower().strip()

        # Check password strength
        valid_pwd, pwd_err = validate_password_strength(request.password)
        if not valid_pwd:
            raise ValueError(pwd_err)

        # Check existing user
        existing = db.query(User).filter(User.email == clean_email).first()
        if existing:
            if existing.email_verified and existing.password_hash is not None:
                raise ValueError("An account with this email address already exists.")
            else:
                # Update user password & name (for unverified user or OAuth/OTP user setting initial password)
                existing.full_name = request.full_name.strip()
                existing.password_hash = hash_password(request.password)
                existing.updated_at = utc_now()
                user = existing
        else:
            user = User(
                id=str(uuid.uuid4()),
                full_name=request.full_name.strip(),
                email=clean_email,
                password_hash=hash_password(request.password),
                email_verified=False,
                created_at=utc_now(),
                updated_at=utc_now(),
            )
            db.add(user)

        db.commit()

        # Generate OTP for email verification
        otp, _ = generate_and_save_otp(db, clean_email, purpose="signup")
        sent = send_otp_email(clean_email, otp, purpose="signup")
        if not sent:
            raise ValueError(
                "Account created, but verification email could not be delivered. "
                "Please verify your SMTP configuration in backend/.env."
            )

        return user, otp

    @staticmethod
    def verify_signup_otp(
        db: Session,
        email: str,
        otp: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """
        Verify signup OTP, mark account as verified, issue session tokens.
        """
        clean_email = email.lower().strip()
        verify_otp(db, clean_email, otp, purpose="signup")

        user = db.query(User).filter(User.email == clean_email).first()
        if not user:
            raise ValueError("User account not found.")

        user.email_verified = True
        user.last_login = utc_now()
        db.commit()

        access_token = create_access_token(user.id, user.email)
        refresh_token = create_refresh_token_session(
            db, user.id, ip_address=ip_address, user_agent=user_agent
        )

        return user, access_token, refresh_token

    @staticmethod
    def authenticate_password(
        db: Session,
        request: LoginRequest,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """
        Authenticate with email and password.
        """
        clean_email = request.email.lower().strip()
        user = db.query(User).filter(User.email == clean_email).first()

        # Constant-time prevention against email enumeration timing
        if not user:
            # Perform dummy verify to equalize response time
            verify_password("dummy_password", "$2b$12$e80yq9gq09qy8e90qy8e09yq809ey809q")
            raise ValueError("Invalid email or password.")

        if not user.password_hash:
            raise ValueError(
                "This account was registered using Google Sign-In or Email OTP and does not have a password set. "
                "Please sign in with Google or Email OTP, or use 'Forgot password' to create a password."
            )

        if not verify_password(request.password, user.password_hash):
            raise ValueError("Invalid email or password.")

        if not user.email_verified:
            # Trigger OTP verification if cooldown permits
            try:
                otp, _ = generate_and_save_otp(db, clean_email, purpose="signup")
                sent = send_otp_email(clean_email, otp, purpose="signup")
                if not sent:
                    raise ValueError(
                        "Your email is not verified, and the verification email could not be sent. "
                        "Please verify your SMTP configuration in backend/.env."
                    )
            except ValueError as ve:
                if "wait" not in str(ve).lower():
                    raise
            raise ValueError("Please verify your email address. A verification code has been sent to your inbox.")

        user.last_login = utc_now()
        db.commit()

        access_token = create_access_token(user.id, user.email)
        refresh_token = create_refresh_token_session(
            db, user.id, ip_address=ip_address, user_agent=user_agent
        )

        return user, access_token, refresh_token

    @staticmethod
    def send_login_otp(db: Session, email: str) -> int:
        """
        Dispatch 6-digit OTP for passwordless email login.
        """
        clean_email = email.lower().strip()
        otp, cooldown = generate_and_save_otp(db, clean_email, purpose="login")
        sent = send_otp_email(clean_email, otp, purpose="login")
        if not sent:
            raise RuntimeError(
                "Failed to deliver sign-in verification code via email. "
                "Please verify your SMTP configuration in backend/.env."
            )
        return cooldown

    @staticmethod
    def verify_login_otp(
        db: Session,
        email: str,
        otp: str,
        full_name: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """
        Verify passwordless OTP. If user doesn't exist, automatically create verified account.
        """
        clean_email = email.lower().strip()
        verify_otp(db, clean_email, otp, purpose="login")

        user = db.query(User).filter(User.email == clean_email).first()
        if not user:
            # Create user on first login
            name = full_name.strip() if full_name else clean_email.split("@")[0].title()
            user = User(
                id=str(uuid.uuid4()),
                full_name=name,
                email=clean_email,
                email_verified=True,
                created_at=utc_now(),
                updated_at=utc_now(),
                last_login=utc_now(),
            )
            db.add(user)
        else:
            user.email_verified = True
            user.last_login = utc_now()

        db.commit()

        access_token = create_access_token(user.id, user.email)
        refresh_token = create_refresh_token_session(
            db, user.id, ip_address=ip_address, user_agent=user_agent
        )

        return user, access_token, refresh_token

    @staticmethod
    def authenticate_google(
        db: Session,
        google_req: GoogleAuthRequest,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """
        Authenticate with verified Google ID token. Auto-provisions user.
        """
        google_data = verify_google_id_token(google_req.id_token)
        google_id = google_data["google_id"]
        email = google_data["email"]

        # Check by google_id or email
        user = db.query(User).filter(
            (User.google_id == google_id) | (User.email == email)
        ).first()

        if user:
            # Link google_id if existing email account
            if not user.google_id:
                user.google_id = google_id
            if not user.profile_picture and google_data.get("profile_picture"):
                user.profile_picture = google_data["profile_picture"]
            user.email_verified = True
            user.last_login = utc_now()
        else:
            # Create new Google user
            user = User(
                id=str(uuid.uuid4()),
                full_name=google_data["full_name"],
                email=email,
                google_id=google_id,
                email_verified=True,
                profile_picture=google_data.get("profile_picture"),
                created_at=utc_now(),
                updated_at=utc_now(),
                last_login=utc_now(),
            )
            db.add(user)

        db.commit()

        access_token = create_access_token(user.id, user.email)
        refresh_token = create_refresh_token_session(
            db, user.id, ip_address=ip_address, user_agent=user_agent
        )

        return user, access_token, refresh_token

    @staticmethod
    def forgot_password(db: Session, email: str) -> None:
        """
        Send password reset OTP.
        Always returns generic success to prevent email enumeration.
        """
        clean_email = email.lower().strip()
        user = db.query(User).filter(User.email == clean_email).first()
        if user:
            try:
                otp, _ = generate_and_save_otp(db, clean_email, purpose="password_reset")
                send_otp_email(clean_email, otp, purpose="password_reset")
            except Exception as e:
                logger.warning(f"Forgot password cooldown/dispatch: {e}")

    @staticmethod
    def reset_password(
        db: Session, request: ResetPasswordRequest
    ) -> None:
        """
        Verify password reset OTP and update password.
        """
        clean_email = request.email.lower().strip()

        # Validate password strength
        valid_pwd, pwd_err = validate_password_strength(request.new_password)
        if not valid_pwd:
            raise ValueError(pwd_err)

        # Verify OTP
        verify_otp(db, clean_email, request.otp, purpose="password_reset")

        user = db.query(User).filter(User.email == clean_email).first()
        if not user:
            raise ValueError("User not found.")

        user.password_hash = hash_password(request.new_password)
        user.email_verified = True
        user.updated_at = utc_now()
        db.commit()

    @staticmethod
    def refresh_access_token(
        db: Session,
        raw_refresh_token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        """
        Rotate refresh token and issue new access token.
        """
        user, new_refresh_token = rotate_refresh_token(
            db, raw_refresh_token, ip_address=ip_address, user_agent=user_agent
        )
        new_access_token = create_access_token(user.id, user.email)
        return user, new_access_token, new_refresh_token

    @staticmethod
    def logout(db: Session, raw_refresh_token: Optional[str]) -> None:
        """
        Revoke refresh token session in database.
        """
        if raw_refresh_token:
            revoke_refresh_token(db, raw_refresh_token)
