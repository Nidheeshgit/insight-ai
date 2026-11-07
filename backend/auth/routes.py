"""
INSIGHT AI — Authentication API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from database.models import get_db, User
from schemas.auth_schemas import (
    SignupRequest,
    LoginRequest,
    GoogleAuthRequest,
    SendOTPRequest,
    VerifyOTPRequest,
    ResendOTPRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    AuthResponse,
    UserResponse,
    MessageResponse,
    TokenResponse,
)
from auth.auth_service import AuthService, set_auth_cookies, clear_auth_cookies
from auth.dependencies import get_current_user
from auth.otp_service import generate_and_save_otp
from auth.email_service import send_otp_email
from core.logging_config import logger

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _client_info(request: Request) -> tuple[str | None, str | None]:
    ip = request.client.host if request.client else None
    agent = request.headers.get("User-Agent")
    return ip, agent


@router.post("/signup", response_model=MessageResponse)
def signup(req: SignupRequest, db: Session = Depends(get_db)):
    try:
        user, _ = AuthService.register_user(db, req)
        return MessageResponse(
            message="Account created! Please verify your email with the 6-digit code sent to your inbox.",
            success=True,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Signup error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to complete registration. Please try again.",
        )


@router.post("/login", response_model=AuthResponse)
def login(
    req: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    ip, agent = _client_info(request)
    try:
        user, access_token, refresh_token = AuthService.authenticate_password(
            db, req, ip_address=ip, user_agent=agent
        )
        set_auth_cookies(response, access_token, refresh_token)
        return AuthResponse(
            user=UserResponse.model_validate(user),
            access_token=access_token,
            message="Signed in successfully.",
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed. Please try again.",
        )


@router.post("/google", response_model=AuthResponse)
def google_auth(
    req: GoogleAuthRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    ip, agent = _client_info(request)
    try:
        user, access_token, refresh_token = AuthService.authenticate_google(
            db, req, ip_address=ip, user_agent=agent
        )
        set_auth_cookies(response, access_token, refresh_token)
        return AuthResponse(
            user=UserResponse.model_validate(user),
            access_token=access_token,
            message="Google sign-in successful.",
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Google auth error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google authentication failed. Please try again.",
        )


@router.post("/send-otp", response_model=MessageResponse)
def send_otp(req: SendOTPRequest, db: Session = Depends(get_db)):
    try:
        cooldown = AuthService.send_login_otp(db, req.email)
        return MessageResponse(
            message=f"Verification code sent to {req.email}",
            cooldown_seconds=cooldown,
            success=True,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(re))
    except Exception as e:
        logger.error(f"Send OTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate verification code. Please try again.",
        )


@router.post("/verify-otp", response_model=AuthResponse)
def verify_otp_route(
    req: VerifyOTPRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    ip, agent = _client_info(request)
    try:
        if req.purpose == "signup":
            user, access_token, refresh_token = AuthService.verify_signup_otp(
                db, req.email, req.otp, ip_address=ip, user_agent=agent
            )
        else:
            user, access_token, refresh_token = AuthService.verify_login_otp(
                db, req.email, req.otp, full_name=req.full_name, ip_address=ip, user_agent=agent
            )

        set_auth_cookies(response, access_token, refresh_token)
        return AuthResponse(
            user=UserResponse.model_validate(user),
            access_token=access_token,
            message="Email verified and signed in.",
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Verify OTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Verification error. Please try again.",
        )


@router.post("/resend-otp", response_model=MessageResponse)
def resend_otp(req: ResendOTPRequest, db: Session = Depends(get_db)):
    clean_email = req.email.lower().strip()
    try:
        otp, cooldown = generate_and_save_otp(db, clean_email, purpose=req.purpose)
        sent = send_otp_email(clean_email, otp, purpose=req.purpose)
        if not sent:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to send verification email. Please check your SMTP configuration in backend/.env.",
            )
        return MessageResponse(
            message="A fresh verification code has been dispatched to your email.",
            cooldown_seconds=cooldown,
            success=True,
        )
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(ve))
    except Exception as e:
        logger.error(f"Resend OTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resend verification code.",
        )


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    # Always return generic message to prevent email enumeration
    AuthService.forgot_password(db, req.email)
    return MessageResponse(
        message="If an account exists with this email, a password reset code has been sent.",
        success=True,
    )


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        AuthService.reset_password(db, req)
        return MessageResponse(
            message="Your password has been successfully reset. You can now sign in.",
            success=True,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Reset password error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset failed. Please request a new code.",
        )


@router.post("/refresh", response_model=AuthResponse)
def refresh_session(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        # Check Authorization header fallback
        auth_header = request.headers.get("X-Refresh-Token")
        refresh_token = auth_header

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No refresh session found. Please sign in.",
        )

    ip, agent = _client_info(request)
    try:
        user, access_token, new_refresh_token = AuthService.refresh_access_token(
            db, refresh_token, ip_address=ip, user_agent=agent
        )
        set_auth_cookies(response, access_token, new_refresh_token)
        return AuthResponse(
            user=UserResponse.model_validate(user),
            access_token=access_token,
            message="Session refreshed.",
        )
    except ValueError as ve:
        clear_auth_cookies(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(ve))
    except Exception as e:
        clear_auth_cookies(response)
        logger.error(f"Session refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unable to refresh session. Please sign in.",
        )


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    refresh_token = request.cookies.get("refresh_token")
    AuthService.logout(db, refresh_token)
    clear_auth_cookies(response)
    return MessageResponse(message="Signed out successfully.", success=True)


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
