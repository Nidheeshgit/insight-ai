"""
INSIGHT AI — Google OAuth 2.0 / OpenID Connect Verification Service
"""
from typing import Dict, Any, Optional
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from core.config import GOOGLE_CLIENT_ID
from core.logging_config import logger


def verify_google_id_token(token_string: str) -> Dict[str, Any]:
    """
    Verify Google ID token via official Google Identity Client Libraries.
    Returns normalized dictionary with:
      - google_id: str
      - email: str
      - full_name: str
      - profile_picture: str | None
      - email_verified: bool
    Raises ValueError on invalid token, audience mismatch, or expiration.
    """
    if not token_string:
        raise ValueError("Google ID token is required.")

    request = google_requests.Request()

    try:
        # If GOOGLE_CLIENT_ID is configured, verify audience strictly;
        # otherwise verify token integrity against Google's public certs.
        audience = GOOGLE_CLIENT_ID if GOOGLE_CLIENT_ID else None
        id_info = id_token.verify_oauth2_token(token_string, request, audience)

        email = id_info.get("email")
        if not email:
            raise ValueError("Google account has no associated email address.")

        email_verified = id_info.get("email_verified", False)
        if not email_verified:
            raise ValueError("Google account email is not verified.")

        return {
            "google_id": id_info.get("sub"),
            "email": email.lower().strip(),
            "full_name": id_info.get("name") or email.split("@")[0],
            "profile_picture": id_info.get("picture"),
            "email_verified": True,
        }

    except ValueError as ve:
        logger.warning(f"Google ID token verification failed: {ve}")
        raise ValueError(f"Google authentication failed: {str(ve)}")
    except Exception as e:
        logger.error(f"Unexpected error validating Google ID token: {e}")
        raise ValueError("Unable to verify Google credentials. Please try again.")
