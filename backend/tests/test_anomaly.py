"""
Tests — Anomaly Detection endpoints
"""
import io
import pandas as pd
import numpy as np


def _upload_numeric_dataset(client):
    """Upload a dataset with known outliers."""
    data = [10, 12, 11, 13, 10, 12, 1000, 11, 13, 10, -500, 12]
    df = pd.DataFrame({"Value": data, "Label": [f"r{i}" for i in range(len(data))]})
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    resp = client.post(
        "/api/upload",
        files={"file": ("outliers.csv", buf.getvalue(), "text/csv")},
    )
    return resp.json()["dataset_id"]


def test_iqr_anomaly_detection(client):
    did = _upload_numeric_dataset(client)
    resp = client.post("/api/anomaly/detect", json={
        "dataset_id": did,
        "column": "Value",
        "method": "iqr",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["method"] == "IQR"
    assert data["anomaly_count"] >= 2   # 1000 and -500 are outliers
    assert "normal_range" in data
    assert data["anomaly_percentage"] > 0


def test_zscore_anomaly_detection(client):
    did = _upload_numeric_dataset(client)
    resp = client.post("/api/anomaly/detect", json={
        "dataset_id": did,
        "column": "Value",
        "method": "zscore",
        "threshold": 2.0,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["method"] == "Z-score"
    assert data["anomaly_count"] >= 1


def test_anomaly_non_numeric_column(client, uploaded_dataset_id):
    """Requesting anomaly detection on a text column should return 422."""
    resp = client.post("/api/anomaly/detect", json={
        "dataset_id": uploaded_dataset_id,
        "column": "Region",   # text column
        "method": "iqr",
    })
    assert resp.status_code == 422


def test_anomaly_missing_column(client, uploaded_dataset_id):
    resp = client.post("/api/anomaly/detect", json={
        "dataset_id": uploaded_dataset_id,
        "column": "NonExistentColumn",
        "method": "iqr",
    })
    assert resp.status_code == 422


def test_anomaly_invalid_method(client, uploaded_dataset_id):
    resp = client.post("/api/anomaly/detect", json={
        "dataset_id": uploaded_dataset_id,
        "column": "Revenue",
        "method": "invalid_method",
    })
    assert resp.status_code == 400
