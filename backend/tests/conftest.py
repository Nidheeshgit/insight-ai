"""
Shared test fixtures for INSIGHT AI
"""
import io
import uuid
import pytest
import pandas as pd
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from database.models import User, engine
from auth.token_service import create_access_token
from unittest.mock import patch


@pytest.fixture(autouse=True)
def mock_smtp_delivery():
    """Mock send_otp_email in route/service callers so integration tests don't make real SMTP network calls."""
    with patch("auth.auth_service.send_otp_email", return_value=True), \
         patch("auth.routes.send_otp_email", return_value=True):
        yield


@pytest.fixture
def client():
    """Create a FastAPI test client with an authenticated session."""
    from main import app

    uid = "test_user_" + str(uuid.uuid4())[:8]
    email = f"{uid}@insightai.com"
    with Session(engine) as db:
        user = User(
            id=uid,
            email=email,
            full_name="Test User",
            email_verified=True,
        )
        db.merge(user)
        db.commit()

    token = create_access_token(uid, email)
    c = TestClient(app)
    c.headers["Authorization"] = f"Bearer {token}"
    return c


@pytest.fixture
def anon_client():
    """Unauthenticated client for explicit security verification."""
    from main import app
    return TestClient(app)


@pytest.fixture
def sample_csv_bytes():
    """A minimal valid CSV dataset."""
    df = pd.DataFrame({
        "Region":   ["North", "South", "East", "West", "North", "South"],
        "Revenue":  [50000, 30000, 70000, 20000, 60000, 40000],
        "Units":    [100, 80, 150, 60, 120, 90],
        "Category": ["A", "B", "A", "C", "B", "A"],
    })
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()


@pytest.fixture
def sample_excel_bytes():
    """A minimal valid Excel dataset."""
    df = pd.DataFrame({
        "Product": ["Alpha", "Beta", "Gamma", "Delta"],
        "Price":   [19.99, 34.50, 9.99, 55.0],
        "Stock":   [100, 50, 200, 30],
    })
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    return buf.getvalue()


@pytest.fixture
def uploaded_dataset_id(client, sample_csv_bytes):
    """Upload a dataset and return its ID."""
    resp = client.post(
        "/api/upload",
        files={"file": ("test.csv", sample_csv_bytes, "text/csv")},
    )
    assert resp.status_code == 200
    return resp.json()["dataset_id"]
