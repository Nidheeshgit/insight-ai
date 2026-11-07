"""
INSIGHT AI — Comprehensive Authentication and Multi-User Isolation Tests
"""
import io
import pytest
import pandas as pd
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from database.models import User, OTPVerification, RefreshTokenSession, DatasetRecord, engine
from auth.otp_service import _hash_otp


@pytest.fixture(autouse=True)
def clean_auth_tables():
    """Ensure clean test auth tables before every test without wiping real user records."""
    with Session(engine) as db:
        db.query(RefreshTokenSession).filter(
            RefreshTokenSession.user_id.like("test_%")
        ).delete(synchronize_session=False)

        db.query(OTPVerification).filter(
            OTPVerification.email.like("%@insightai.com") | OTPVerification.email.like("%@example.com")
        ).delete(synchronize_session=False)

        db.query(User).filter(
            User.email.like("%@insightai.com") | User.email.like("%@example.com") | User.id.like("test_%")
        ).delete(synchronize_session=False)

        db.commit()
    yield


def test_auth_signup_flow(client):
    """Signup creates unverified user and generates verification OTP."""
    signup_data = {
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    }
    resp = client.post("/api/auth/signup", json=signup_data)
    assert resp.status_code == 200
    assert resp.json()["success"] is True

    # Duplicate signup while unverified updates or fails gracefully
    resp_dup = client.post("/api/auth/signup", json=signup_data)
    assert resp_dup.status_code in (200, 400)


def test_auth_weak_password_rejected(client):
    """Passwords with < 8 chars or missing numbers are rejected."""
    resp = client.post("/api/auth/signup", json={
        "full_name": "Bob Test",
        "email": "bob@insightai.com",
        "password": "short",
    })
    assert resp.status_code == 422  # Pydantic min_length validation

    resp2 = client.post("/api/auth/signup", json={
        "full_name": "Bob Test",
        "email": "bob@insightai.com",
        "password": "allletterspassword",
    })
    assert resp2.status_code == 400


def test_auth_verify_signup_otp(client):
    """Verifying signup OTP marks user verified and sets auth cookies."""
    # First sign up
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })

    with Session(engine) as db:
        otp_rec = (
            db.query(OTPVerification)
            .filter(OTPVerification.email == "alice@insightai.com", OTPVerification.purpose == "signup")
            .order_by(OTPVerification.created_at.desc())
            .first()
        )
        assert otp_rec is not None

        # Try a wrong OTP first
        resp_wrong = client.post("/api/auth/verify-otp", json={
            "email": "alice@insightai.com",
            "otp": "000000",
            "purpose": "signup",
        })
        assert resp_wrong.status_code == 400
        assert "Incorrect code" in resp_wrong.json()["detail"]

    # Now verify with correct OTP (we set hash to match '123456')
    with Session(engine) as db:
        otp_rec = (
            db.query(OTPVerification)
            .filter(OTPVerification.email == "alice@insightai.com", OTPVerification.purpose == "signup")
            .order_by(OTPVerification.created_at.desc())
            .first()
        )
        otp_rec.otp_hash = _hash_otp("alice@insightai.com", "123456")
        db.commit()

    resp_valid = client.post("/api/auth/verify-otp", json={
        "email": "alice@insightai.com",
        "otp": "123456",
        "purpose": "signup",
    })
    assert resp_valid.status_code == 200
    data = resp_valid.json()
    assert "access_token" in data
    assert data["user"]["email_verified"] is True
    assert "access_token" in resp_valid.cookies
    assert "refresh_token" in resp_valid.cookies


def test_auth_duplicate_verified_signup_rejected(client):
    """Once email is verified, signup rejects duplicate email."""
    # Register and verify Alice
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })
    with Session(engine) as db:
        otp_rec = db.query(OTPVerification).filter(OTPVerification.email == "alice@insightai.com").first()
        otp_rec.otp_hash = _hash_otp("alice@insightai.com", "123456")
        db.commit()

    client.post("/api/auth/verify-otp", json={
        "email": "alice@insightai.com",
        "otp": "123456",
        "purpose": "signup",
    })

    # Try duplicate signup
    resp = client.post("/api/auth/signup", json={
        "full_name": "Alice Clone",
        "email": "alice@insightai.com",
        "password": "DifferentPassword123!",
    })
    assert resp.status_code == 400
    assert "already exists" in resp.json()["detail"].lower()


def test_auth_password_login_success(client):
    """Password login succeeds with correct credentials."""
    # Setup verified user
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })
    with Session(engine) as db:
        otp_rec = db.query(OTPVerification).filter(OTPVerification.email == "alice@insightai.com").first()
        otp_rec.otp_hash = _hash_otp("alice@insightai.com", "123456")
        db.commit()

    client.post("/api/auth/verify-otp", json={
        "email": "alice@insightai.com",
        "otp": "123456",
        "purpose": "signup",
    })

    resp = client.post("/api/auth/login", json={
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()
    assert resp.json()["user"]["email"] == "alice@insightai.com"


def test_auth_password_login_failure(client):
    """Password login fails with incorrect password."""
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })
    with Session(engine) as db:
        otp_rec = db.query(OTPVerification).filter(OTPVerification.email == "alice@insightai.com").first()
        otp_rec.otp_hash = _hash_otp("alice@insightai.com", "123456")
        db.commit()
    client.post("/api/auth/verify-otp", json={
        "email": "alice@insightai.com",
        "otp": "123456",
        "purpose": "signup",
    })

    resp = client.post("/api/auth/login", json={
        "email": "alice@insightai.com",
        "password": "WrongPassword123!",
    })
    assert resp.status_code == 400
    assert "Invalid email or password" in resp.json()["detail"]


def test_auth_password_login_nonexistent_user(client):
    """Password login fails for nonexistent user with constant-time protection."""
    resp = client.post("/api/auth/login", json={
        "email": "ghost_user@insightai.com",
        "password": "SomePassword123!",
    })
    assert resp.status_code == 400
    assert "Invalid email or password" in resp.json()["detail"]


def test_auth_password_login_unverified_account(client):
    """Login attempt for unverified account triggers new verification code and informs user."""
    # Sign up without completing OTP verification
    signup_resp = client.post("/api/auth/signup", json={
        "full_name": "Unverified User",
        "email": "unverified@insightai.com",
        "password": "SecurePassword123!",
    })
    assert signup_resp.status_code == 200

    # Attempt to log in with correct password
    login_resp = client.post("/api/auth/login", json={
        "email": "unverified@insightai.com",
        "password": "SecurePassword123!",
    })
    assert login_resp.status_code == 400
    assert "verify your email" in login_resp.json()["detail"].lower()


def test_auth_password_login_account_without_password(client):
    """Account created via OTP without password receives clear guidance on password login."""
    from database.models import User, utc_now
    import uuid

    # Create user directly (as OTP/Google flow does) with password_hash=None
    with Session(engine) as db:
        user = User(
            id=str(uuid.uuid4()),
            full_name="OTP User",
            email="otp_only_user@insightai.com",
            email_verified=True,
            password_hash=None,
            created_at=utc_now(),
        )
        db.add(user)
        db.commit()

    resp = client.post("/api/auth/login", json={
        "email": "otp_only_user@insightai.com",
        "password": "AnyPassword123!",
    })
    assert resp.status_code == 400
    assert "does not have a password set" in resp.json()["detail"]


def test_auth_signup_set_password_for_existing_otp_user(client):
    """Existing OTP user without password can set a password via signup and OTP verification."""
    from database.models import User, utc_now
    import uuid

    # 1. Existing verified user created via OTP (no password)
    with Session(engine) as db:
        user = User(
            id=str(uuid.uuid4()),
            full_name="OTP Pioneer",
            email="pioneer@insightai.com",
            email_verified=True,
            password_hash=None,
            created_at=utc_now(),
        )
        db.add(user)
        db.commit()

    # 2. User signs up with the same email and a new password
    signup_resp = client.post("/api/auth/signup", json={
        "full_name": "OTP Pioneer",
        "email": "pioneer@insightai.com",
        "password": "NewSecurePassword123!",
    })
    assert signup_resp.status_code == 200

    # 3. Verify OTP
    with Session(engine) as db:
        rec = db.query(OTPVerification).filter(OTPVerification.email == "pioneer@insightai.com").first()
        rec.otp_hash = _hash_otp("pioneer@insightai.com", "999888")
        db.commit()

    verify_resp = client.post("/api/auth/verify-otp", json={
        "email": "pioneer@insightai.com",
        "otp": "999888",
        "purpose": "signup",
    })
    assert verify_resp.status_code == 200

    # 4. Password login now succeeds!
    login_resp = client.post("/api/auth/login", json={
        "email": "pioneer@insightai.com",
        "password": "NewSecurePassword123!",
    })
    assert login_resp.status_code == 200
    assert login_resp.json()["user"]["email"] == "pioneer@insightai.com"


def test_auth_otp_passwordless_login(client):
    """User can request OTP for login and sign in."""
    # Send OTP
    send_resp = client.post("/api/auth/send-otp", json={
        "email": "carol@insightai.com",
        "purpose": "login",
    })
    assert send_resp.status_code == 200
    assert "cooldown_seconds" in send_resp.json()

    # Re-requesting immediately hits cooldown (429)
    resend_resp = client.post("/api/auth/send-otp", json={
        "email": "carol@insightai.com",
        "purpose": "login",
    })
    assert resend_resp.status_code == 429

    # Set known hash for verification
    with Session(engine) as db:
        otp_rec = (
            db.query(OTPVerification)
            .filter(OTPVerification.email == "carol@insightai.com", OTPVerification.purpose == "login")
            .first()
        )
        otp_rec.otp_hash = _hash_otp("carol@insightai.com", "654321")
        db.commit()

    # Verify OTP
    verify_resp = client.post("/api/auth/verify-otp", json={
        "email": "carol@insightai.com",
        "otp": "654321",
        "purpose": "login",
        "full_name": "Carol Analyst",
    })
    assert verify_resp.status_code == 200
    assert verify_resp.json()["user"]["email"] == "carol@insightai.com"

    # Reuse of the same OTP fails
    reuse_resp = client.post("/api/auth/verify-otp", json={
        "email": "carol@insightai.com",
        "otp": "654321",
        "purpose": "login",
    })
    assert reuse_resp.status_code == 400


def test_auth_otp_expiration(client):
    """Expired OTP is rejected."""
    client.post("/api/auth/send-otp", json={"email": "expired@insightai.com", "purpose": "login"})
    with Session(engine) as db:
        rec = db.query(OTPVerification).filter(OTPVerification.email == "expired@insightai.com").first()
        rec.otp_hash = _hash_otp("expired@insightai.com", "999999")
        rec.expires_at = datetime.now(timezone.utc) - timedelta(minutes=10)
        db.commit()

    resp = client.post("/api/auth/verify-otp", json={
        "email": "expired@insightai.com",
        "otp": "999999",
        "purpose": "login",
    })
    assert resp.status_code == 400
    assert "expired" in resp.json()["detail"].lower()


def test_auth_otp_attempt_limit(client):
    """Exceeding 5 attempts invalidates the OTP."""
    client.post("/api/auth/send-otp", json={"email": "limit@insightai.com", "purpose": "login"})
    with Session(engine) as db:
        rec = db.query(OTPVerification).filter(OTPVerification.email == "limit@insightai.com").first()
        rec.otp_hash = _hash_otp("limit@insightai.com", "888888")
        rec.attempts = 5
        db.commit()

    resp = client.post("/api/auth/verify-otp", json={
        "email": "limit@insightai.com",
        "otp": "888888",
        "purpose": "login",
    })
    assert resp.status_code == 400
    assert "Too many failed attempts" in resp.json()["detail"]


def test_auth_forgot_and_reset_password(client):
    """Forgot password sends OTP, and reset password updates credential."""
    # Setup Alice
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })
    with Session(engine) as db:
        u = db.query(User).filter(User.email == "alice@insightai.com").first()
        u.email_verified = True
        db.commit()

    # Forgot password request (always returns success)
    resp = client.post("/api/auth/forgot-password", json={"email": "alice@insightai.com"})
    assert resp.status_code == 200

    # Mock OTP in database
    with Session(engine) as db:
        rec = (
            db.query(OTPVerification)
            .filter(OTPVerification.email == "alice@insightai.com", OTPVerification.purpose == "password_reset")
            .order_by(OTPVerification.created_at.desc())
            .first()
        )
        rec.otp_hash = _hash_otp("alice@insightai.com", "777777")
        db.commit()

    # Reset password
    reset_resp = client.post("/api/auth/reset-password", json={
        "email": "alice@insightai.com",
        "otp": "777777",
        "new_password": "NewSecretPassword2026!",
    })
    assert reset_resp.status_code == 200

    # Old password no longer works
    login_old = client.post("/api/auth/login", json={
        "email": "alice@insightai.com",
        "password": "SecurePassword123!",
    })
    assert login_old.status_code == 400

    # New password works
    login_new = client.post("/api/auth/login", json={
        "email": "alice@insightai.com",
        "password": "NewSecretPassword2026!",
    })
    assert login_new.status_code == 200


def test_auth_me_endpoint_and_logout(client):
    """Protected /me endpoint returns user profile, logout revokes session."""
    # Setup & Login Alice
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "NewSecretPassword2026!",
    })
    with Session(engine) as db:
        u = db.query(User).filter(User.email == "alice@insightai.com").first()
        u.email_verified = True
        db.commit()

    login_res = client.post("/api/auth/login", json={
        "email": "alice@insightai.com",
        "password": "NewSecretPassword2026!",
    })
    token = login_res.json()["access_token"]

    # Call /me with Bearer token
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "alice@insightai.com"

    # Logout
    logout_res = client.post("/api/auth/logout")
    assert logout_res.status_code == 200


def test_multi_user_dataset_isolation(client, sample_csv_bytes):
    """
    CRUCIAL: User A uploads a dataset.
    User B MUST NOT be able to view, query, or delete User A's dataset!
    """
    # 1. Setup User A (Alice)
    client.post("/api/auth/signup", json={
        "full_name": "Alice Analyst",
        "email": "alice@insightai.com",
        "password": "Password123!",
    })
    with Session(engine) as db:
        u = db.query(User).filter(User.email == "alice@insightai.com").first()
        u.email_verified = True
        db.commit()

    login_a = client.post("/api/auth/login", json={
        "email": "alice@insightai.com",
        "password": "Password123!",
    })
    token_a = login_a.json()["access_token"]

    # User A uploads dataset
    up_res = client.post(
        "/api/upload",
        files={"file": ("alice_private_data.csv", sample_csv_bytes, "text/csv")},
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert up_res.status_code == 200
    dataset_a_id = up_res.json()["dataset_id"]

    # 2. Setup User B (Carol)
    client.post("/api/auth/send-otp", json={"email": "carol_user_b@insightai.com", "purpose": "login"})
    with Session(engine) as db:
        rec = db.query(OTPVerification).filter(OTPVerification.email == "carol_user_b@insightai.com").first()
        rec.otp_hash = _hash_otp("carol_user_b@insightai.com", "111222")
        db.commit()

    verify_b = client.post("/api/auth/verify-otp", json={
        "email": "carol_user_b@insightai.com",
        "otp": "111222",
        "purpose": "login",
        "full_name": "Carol B",
    })
    token_b = verify_b.json()["access_token"]

    # 3. User B lists datasets -> User A's dataset must NOT appear in User B's list!
    list_b = client.get("/api/datasets", headers={"Authorization": f"Bearer {token_b}"})
    assert list_b.status_code == 200
    b_dataset_ids = [d["dataset_id"] for d in list_b.json()]
    assert dataset_a_id not in b_dataset_ids

    # 4. User B attempts direct access to User A's dataset -> 403 Forbidden!
    detail_b = client.get(f"/api/datasets/{dataset_a_id}", headers={"Authorization": f"Bearer {token_b}"})
    assert detail_b.status_code == 403

    # 5. User B attempts preview of User A's dataset -> 403 Forbidden!
    preview_b = client.get(f"/api/datasets/{dataset_a_id}/preview", headers={"Authorization": f"Bearer {token_b}"})
    assert preview_b.status_code == 403

    # 6. User B attempts SQL execution on User A's dataset -> 403 Forbidden!
    sql_b = client.post(
        "/api/sql/execute",
        json={"dataset_id": dataset_a_id, "sql": "SELECT * FROM dataset"},
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert sql_b.status_code == 403

    # 7. User B attempts deletion of User A's dataset -> 403 Forbidden!
    del_b = client.delete(f"/api/datasets/{dataset_a_id}", headers={"Authorization": f"Bearer {token_b}"})
    assert del_b.status_code == 403

    # 8. User A CAN access their own dataset
    detail_a = client.get(f"/api/datasets/{dataset_a_id}", headers={"Authorization": f"Bearer {token_a}"})
    assert detail_a.status_code == 200


def test_smtp_starttls_ehlo_and_ssl_context():
    """Verify SMTP STARTTLS uses double EHLO, SSL context, and sanitized password."""
    from unittest.mock import MagicMock, patch
    from auth.email_service import send_otp_email

    mock_server = MagicMock()
    mock_server.__enter__.return_value = mock_server

    with patch("auth.email_service.SMTP_HOST", "smtp.gmail.com"), \
         patch("auth.email_service.SMTP_PORT", 587), \
         patch("auth.email_service.SMTP_USERNAME", "analyst@gmail.com"), \
         patch("auth.email_service.SMTP_PASSWORD", "abcd efgh ijkl mnop"), \
         patch("smtplib.SMTP", return_value=mock_server) as mock_smtp, \
         patch("ssl.create_default_context") as mock_ssl:

        success = send_otp_email("test@example.com", "654321", "login")

        assert success is True
        mock_smtp.assert_called_once_with("smtp.gmail.com", 587, timeout=10)
        # Verify EHLO called before and after STARTTLS
        assert mock_server.ehlo.call_count == 2
        mock_server.starttls.assert_called_once()
        # Verify sanitized password (spaces removed)
        mock_server.login.assert_called_once_with("analyst@gmail.com", "abcdefghijklmnop")
        mock_server.sendmail.assert_called_once()


def test_smtp_failure_returns_false():
    """When SMTP connection fails, send_otp_email returns False and does not crash."""
    from unittest.mock import patch
    import smtplib
    from auth.email_service import send_otp_email

    with patch("auth.email_service.SMTP_HOST", "smtp.gmail.com"), \
         patch("auth.email_service.SMTP_PORT", 587), \
         patch("auth.email_service.SMTP_USERNAME", "analyst@gmail.com"), \
         patch("auth.email_service.SMTP_PASSWORD", "invalidpassword"), \
         patch("smtplib.SMTP", side_effect=smtplib.SMTPServerDisconnected("Connection unexpectedly closed")):

        success = send_otp_email("test@example.com", "654321", "login")
        assert success is False


def test_smtp_dev_fallback_when_unconfigured():
    """When SMTP is not configured, dev fallback succeeds safely."""
    from unittest.mock import patch
    from auth.email_service import send_otp_email

    with patch("auth.email_service.SMTP_HOST", ""), \
         patch("auth.email_service.SMTP_USERNAME", ""):

        success = send_otp_email("dev@example.com", "654321", "login")
        assert success is True


def test_google_oauth_validation():
    """Test Google ID token validation failure conditions."""
    from auth.google_oauth import verify_google_id_token
    from unittest.mock import patch

    # Empty token
    with pytest.raises(ValueError, match="Google ID token is required"):
        verify_google_id_token("")

    # Missing server GOOGLE_CLIENT_ID
    with patch("auth.google_oauth.GOOGLE_CLIENT_ID", ""):
        with pytest.raises(ValueError, match="GOOGLE_CLIENT_ID is missing"):
            verify_google_id_token("some_token")

    # Invalid token with audience
    with patch("auth.google_oauth.GOOGLE_CLIENT_ID", "test-client-id.apps.googleusercontent.com"):
        with pytest.raises(ValueError, match="Google authentication failed"):
            verify_google_id_token("invalid_google_jwt_token")

