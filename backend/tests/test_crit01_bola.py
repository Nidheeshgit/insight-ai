"""
Comprehensive Security Verification Tests for CRIT-01: Broken Object-Level Authorization (BOLA / IDOR)
Proves:
1. Anonymous users receive HTTP 401 across all private data & analytical endpoints.
2. User A cannot retrieve User B's dataset (returns 403 Forbidden).
3. User A cannot preview User B's dataset (returns 403 Forbidden).
4. User A cannot delete User B's dataset (returns 403 Forbidden).
5. User A cannot execute SQL on User B's dataset (returns 403 Forbidden).
6. User A cannot generate SQL from User B's dataset (returns 403 Forbidden).
7. User A cannot run quality analysis or anomaly detection on User B's dataset (returns 403 Forbidden).
8. User A cannot generate visualizations from User B's dataset (returns 403 Forbidden).
9. Analysis history is strictly isolated (User A cannot view User B's queries/insights).
10. AI conversation memory is isolated by composite key (User A and User B never share message history).
11. Authorized user can access, query, and delete their own dataset normally.
"""
import uuid
import pytest
from sqlalchemy.orm import Session

from database.models import User, engine
from auth.token_service import create_access_token
from services import memory_store
from services.history_store import save_analysis, get_history


@pytest.fixture
def user_a():
    uid = f"user_a_{uuid.uuid4().hex[:8]}"
    email = f"{uid}@example.com"
    with Session(engine) as db:
        u = User(id=uid, email=email, full_name="User Alpha", email_verified=True)
        db.merge(u)
        db.commit()
    token = create_access_token(uid, email)
    return {"id": uid, "email": email, "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture
def user_b():
    uid = f"user_b_{uuid.uuid4().hex[:8]}"
    email = f"{uid}@example.com"
    with Session(engine) as db:
        u = User(id=uid, email=email, full_name="User Beta", email_verified=True)
        db.merge(u)
        db.commit()
    token = create_access_token(uid, email)
    return {"id": uid, "email": email, "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture
def dataset_b(anon_client, user_b, sample_csv_bytes):
    """Dataset uploaded and owned exclusively by User B."""
    resp = anon_client.post(
        "/api/upload",
        files={"file": ("confidential_b.csv", sample_csv_bytes, "text/csv")},
        headers=user_b["headers"],
    )
    assert resp.status_code == 200
    return resp.json()["dataset_id"]


# ── 1. ANONYMOUS REQUESTS ARE REJECTED (HTTP 401) ───────────────────────────

def test_anonymous_requests_rejected_across_all_endpoints(anon_client, dataset_b):
    """Prove that every private data endpoint strictly returns HTTP 401 without auth."""
    # Upload
    assert anon_client.post("/api/upload").status_code == 401

    # Datasets
    assert anon_client.get("/api/datasets").status_code == 401
    assert anon_client.get(f"/api/datasets/{dataset_b}").status_code == 401
    assert anon_client.get(f"/api/datasets/{dataset_b}/preview").status_code == 401
    assert anon_client.delete(f"/api/datasets/{dataset_b}").status_code == 401

    # Analysis & History
    assert anon_client.post("/api/analyze", json={"dataset_id": dataset_b, "question": "test"}).status_code == 401
    assert anon_client.post("/api/analyze/stream", json={"dataset_id": dataset_b, "question": "test"}).status_code == 401
    assert anon_client.get("/api/analysis/history").status_code == 401

    # SQL Endpoints (including /sql/validate)
    assert anon_client.post("/api/sql/validate", json={"sql": "SELECT 1"}).status_code == 401
    assert anon_client.post("/api/sql/generate", json={"dataset_id": dataset_b, "question": "test"}).status_code == 401
    assert anon_client.post("/api/sql/execute", json={"dataset_id": dataset_b, "sql": "SELECT 1"}).status_code == 401

    # Quality, Anomaly, Visualization
    assert anon_client.get(f"/api/quality/{dataset_b}").status_code == 401
    assert anon_client.post("/api/anomaly/detect", json={"dataset_id": dataset_b, "column": "Revenue", "method": "iqr"}).status_code == 401
    assert anon_client.post("/api/visualize", json={"dataset_id": dataset_b, "chart_type": "bar", "x_column": "Region", "y_column": "Revenue"}).status_code == 401
    assert anon_client.get(f"/api/visualize/columns/{dataset_b}").status_code == 401


# ── 2. CROSS-USER TAMPERING & ACCESS PROHIBITED (HTTP 403) ───────────────────

def test_user_a_cannot_read_or_query_user_b_dataset(anon_client, user_a, dataset_b):
    """User A cannot access User B's dataset metadata or preview."""
    # Metadata
    res_info = anon_client.get(f"/api/datasets/{dataset_b}", headers=user_a["headers"])
    assert res_info.status_code == 403

    # Preview
    res_prev = anon_client.get(f"/api/datasets/{dataset_b}/preview", headers=user_a["headers"])
    assert res_prev.status_code == 403

    # Dataset listing does not leak User B's dataset to User A
    res_list = anon_client.get("/api/datasets", headers=user_a["headers"])
    assert res_list.status_code == 200
    user_a_dataset_ids = [d["dataset_id"] for d in res_list.json()]
    assert dataset_b not in user_a_dataset_ids


def test_user_a_cannot_delete_user_b_dataset(anon_client, user_a, user_b, dataset_b):
    """User A cannot delete User B's dataset (returns 403, dataset remains intact)."""
    res_del = anon_client.delete(f"/api/datasets/{dataset_b}", headers=user_a["headers"])
    assert res_del.status_code == 403

    # Verify User B can still access their dataset
    res_check = anon_client.get(f"/api/datasets/{dataset_b}", headers=user_b["headers"])
    assert res_check.status_code == 200


def test_user_a_cannot_execute_sql_on_user_b_dataset(anon_client, user_a, dataset_b):
    """User A cannot run SQL queries or generate SQL on User B's dataset."""
    res_sql = anon_client.post(
        "/api/sql/execute",
        json={"dataset_id": dataset_b, "sql": "SELECT * FROM dataset"},
        headers=user_a["headers"],
    )
    assert res_sql.status_code == 403

    res_gen = anon_client.post(
        "/api/sql/generate",
        json={"dataset_id": dataset_b, "question": "highest revenue?"},
        headers=user_a["headers"],
    )
    assert res_gen.status_code == 403


def test_user_a_cannot_run_analytical_modules_on_user_b_dataset(anon_client, user_a, dataset_b):
    """Quality, Anomaly, and Visualization endpoints block User A on User B's data."""
    # Quality
    assert anon_client.get(f"/api/quality/{dataset_b}", headers=user_a["headers"]).status_code == 403

    # Anomaly
    assert anon_client.post(
        "/api/anomaly/detect",
        json={"dataset_id": dataset_b, "column": "Revenue", "method": "iqr"},
        headers=user_a["headers"],
    ).status_code == 403

    # Visualization
    assert anon_client.post(
        "/api/visualize",
        json={"dataset_id": dataset_b, "chart_type": "bar", "x_column": "Region", "y_column": "Revenue"},
        headers=user_a["headers"],
    ).status_code == 403

    # Column inspection
    assert anon_client.get(f"/api/visualize/columns/{dataset_b}", headers=user_a["headers"]).status_code == 403


# ── 3. HISTORY ISOLATION ───────────────────────────────────────────────────

def test_analysis_history_isolation(anon_client, user_a, user_b, dataset_b):
    """History queries strictly filter by authenticated user ID."""
    # Save a record for User B
    aid = save_analysis(
        dataset_id=dataset_b,
        session_id="session_beta_1",
        question="Confidential question from User B",
        answer="Confidential answer for User B",
        user_id=user_b["id"],
    )

    # User A queries history -> User B's record is NOT returned
    res_a = anon_client.get("/api/analysis/history", headers=user_a["headers"])
    assert res_a.status_code == 200
    a_history_ids = [h["analysis_id"] for h in res_a.json()]
    assert aid not in a_history_ids

    # User B queries history -> User B's record IS returned
    res_b = anon_client.get("/api/analysis/history", headers=user_b["headers"])
    assert res_b.status_code == 200
    b_history_ids = [h["analysis_id"] for h in res_b.json()]
    assert aid in b_history_ids


# ── 4. AI CONVERSATION MEMORY ISOLATION ─────────────────────────────────────

def test_conversation_memory_user_isolation(user_a, user_b):
    """Conversation memory uses composite keys (user_id, session_id); no cross-user bleed."""
    session_id = "default"

    # User A adds messages to 'default' session
    memory_store.append_messages(
        session_id=session_id,
        new_messages=[{"role": "user", "content": "Secret prompt from User A"}],
        user_id=user_a["id"],
    )

    # User B adds messages to the SAME 'default' session
    memory_store.append_messages(
        session_id=session_id,
        new_messages=[{"role": "user", "content": "Distinct prompt from User B"}],
        user_id=user_b["id"],
    )

    # Fetch User A's messages
    msgs_a = memory_store.get_messages(session_id=session_id, user_id=user_a["id"])
    assert len(msgs_a) == 1
    assert msgs_a[0]["content"] == "Secret prompt from User A"

    # Fetch User B's messages
    msgs_b = memory_store.get_messages(session_id=session_id, user_id=user_b["id"])
    assert len(msgs_b) == 1
    assert msgs_b[0]["content"] == "Distinct prompt from User B"


# ── 5. LEGITIMATE ACCESS FOR OWNER ─────────────────────────────────────────

def test_owner_can_access_and_delete_own_dataset(anon_client, user_b, sample_csv_bytes):
    """User B can upload, read, execute SQL, and delete their own dataset cleanly."""
    # Upload
    up = anon_client.post(
        "/api/upload",
        files={"file": ("my_data.csv", sample_csv_bytes, "text/csv")},
        headers=user_b["headers"],
    )
    assert up.status_code == 200
    my_id = up.json()["dataset_id"]

    # Read
    assert anon_client.get(f"/api/datasets/{my_id}", headers=user_b["headers"]).status_code == 200
    assert anon_client.get(f"/api/datasets/{my_id}/preview", headers=user_b["headers"]).status_code == 200

    # SQL
    sql_res = anon_client.post(
        "/api/sql/execute",
        json={"dataset_id": my_id, "sql": "SELECT COUNT(*) as cnt FROM dataset"},
        headers=user_b["headers"],
    )
    assert sql_res.status_code == 200

    # Delete
    del_res = anon_client.delete(f"/api/datasets/{my_id}", headers=user_b["headers"])
    assert del_res.status_code == 200

    # Verify deleted
    assert anon_client.get(f"/api/datasets/{my_id}", headers=user_b["headers"]).status_code == 404
