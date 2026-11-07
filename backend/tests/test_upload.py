"""
Tests — Dataset upload endpoints
"""
import io
import pytest
import pandas as pd


def test_upload_csv(client, sample_csv_bytes):
    resp = client.post(
        "/api/upload",
        files={"file": ("sales.csv", sample_csv_bytes, "text/csv")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "dataset_id" in data
    assert data["rows"] == 6
    assert data["columns"] == 4
    assert "preview" in data
    assert len(data["preview"]) <= 20
    assert data["quality_score"] >= 0


def test_upload_excel(client, sample_excel_bytes):
    resp = client.post(
        "/api/upload",
        files={"file": ("products.xlsx", sample_excel_bytes,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["rows"] == 4
    assert data["columns"] == 3


def test_upload_invalid_type(client):
    resp = client.post(
        "/api/upload",
        files={"file": ("report.pdf", b"%PDF-1.4 ...", "application/pdf")},
    )
    assert resp.status_code == 400
    assert "not supported" in resp.json()["detail"].lower()


def test_upload_empty_csv(client):
    empty_csv = b"col1,col2\n"
    resp = client.post(
        "/api/upload",
        files={"file": ("empty.csv", empty_csv, "text/csv")},
    )
    assert resp.status_code == 400


def test_list_datasets(client, uploaded_dataset_id):
    resp = client.get("/api/datasets")
    assert resp.status_code == 200
    datasets = resp.json()
    ids = [d["dataset_id"] for d in datasets]
    assert uploaded_dataset_id in ids


def test_get_dataset_details(client, uploaded_dataset_id):
    resp = client.get(f"/api/datasets/{uploaded_dataset_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["dataset_id"] == uploaded_dataset_id
    assert data["rows"] > 0


def test_get_nonexistent_dataset(client):
    resp = client.get("/api/datasets/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


def test_preview_dataset(client, uploaded_dataset_id):
    resp = client.get(f"/api/datasets/{uploaded_dataset_id}/preview?limit=3")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["rows"]) == 3


def test_delete_dataset(client, sample_csv_bytes):
    # Upload a fresh one
    resp = client.post(
        "/api/upload",
        files={"file": ("to_delete.csv", sample_csv_bytes, "text/csv")},
    )
    did = resp.json()["dataset_id"]
    del_resp = client.delete(f"/api/datasets/{did}")
    assert del_resp.status_code == 200
    # Should be gone now
    get_resp = client.get(f"/api/datasets/{did}")
    assert get_resp.status_code == 404
