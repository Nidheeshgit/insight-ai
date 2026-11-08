"""
Tests — SQL Workspace endpoints
"""
import io
import pandas as pd


def test_validate_safe_sql(client):
    resp = client.post("/api/sql/validate", json={"sql": "SELECT * FROM dataset LIMIT 10"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["valid"] is True
    assert data["safe"] is True
    assert data["error"] is None


def test_validate_unsafe_sql(client):
    resp = client.post("/api/sql/validate", json={"sql": "DROP TABLE dataset"})
    data = resp.json()
    assert data["safe"] is False


def test_validate_insert_blocked(client):
    resp = client.post("/api/sql/validate", json={
        "sql": "INSERT INTO dataset VALUES (1, 2)"
    })
    assert resp.json()["safe"] is False


def test_execute_select(client, uploaded_dataset_id):
    resp = client.post("/api/sql/execute", json={
        "dataset_id": uploaded_dataset_id,
        "sql": "SELECT Region, Revenue FROM dataset ORDER BY Revenue DESC LIMIT 3",
        "session_id": "test",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "columns" in data
    assert "rows" in data
    assert data["row_count"] <= 3
    assert "execution_time_ms" in data


def test_execute_aggregation(client, uploaded_dataset_id):
    resp = client.post("/api/sql/execute", json={
        "dataset_id": uploaded_dataset_id,
        "sql": "SELECT Region, SUM(Revenue) AS total FROM dataset GROUP BY Region ORDER BY total DESC",
        "session_id": "test",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "Region" in data["columns"]
    assert "total" in data["columns"]


def test_execute_blocked_drop(client, uploaded_dataset_id):
    resp = client.post("/api/sql/execute", json={
        "dataset_id": uploaded_dataset_id,
        "sql": "DROP TABLE dataset",
        "session_id": "test",
    })
    assert resp.status_code == 422


def test_execute_nonexistent_dataset(client):
    resp = client.post("/api/sql/execute", json={
        "dataset_id": "00000000-0000-0000-0000-000000000000",
        "sql": "SELECT * FROM dataset",
        "session_id": "test",
    })
    assert resp.status_code == 404


def test_validate_blocked_read_csv(client):
    resp = client.post("/api/sql/validate", json={"sql": "SELECT * FROM read_csv('test.csv')"})
    data = resp.json()
    assert data["safe"] is False
    assert "read_csv" in data["error"].lower()


def test_validate_blocked_read_parquet(client):
    resp = client.post("/api/sql/validate", json={"sql": "SELECT * FROM read_parquet('/etc/passwd')"})
    data = resp.json()
    assert data["safe"] is False
    assert "read_parquet" in data["error"].lower()


def test_execute_blocked_file_read(client, uploaded_dataset_id):
    resp = client.post("/api/sql/execute", json={
        "dataset_id": uploaded_dataset_id,
        "sql": "SELECT * FROM read_csv('secrets.csv')",
        "session_id": "test",
    })
    assert resp.status_code == 422

