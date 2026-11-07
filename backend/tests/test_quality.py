"""
Tests — Data Quality endpoints
"""


def test_quality_report(client, uploaded_dataset_id):
    resp = client.get(f"/api/quality/{uploaded_dataset_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert "quality_score" in data
    assert 0 <= data["quality_score"] <= 100
    assert "total_rows" in data
    assert "missing_values" in data
    assert "duplicate_rows" in data
    assert "recommendations" in data
    assert isinstance(data["column_quality"], list)


def test_quality_missing_values(client):
    """Dataset with missing values should report them."""
    import io
    import pandas as pd

    df = pd.DataFrame({
        "Name":  ["Alice", None, "Charlie", None],
        "Score": [90, 85, None, 70],
    })
    buf = io.BytesIO()
    df.to_csv(buf, index=False)

    resp = client.post(
        "/api/upload",
        files={"file": ("missing.csv", buf.getvalue(), "text/csv")},
    )
    did = resp.json()["dataset_id"]

    qresp = client.get(f"/api/quality/{did}")
    data = qresp.json()
    assert data["missing_values"]["Name"] > 0 or data["missing_values"]["Score"] > 0
    assert data["quality_score"] < 100


def test_quality_duplicates(client):
    """Dataset with duplicates should report them."""
    import io
    import pandas as pd

    df = pd.DataFrame({
        "ID":    [1, 2, 2, 3],
        "Value": [10, 20, 20, 30],
    })
    buf = io.BytesIO()
    df.to_csv(buf, index=False)

    resp = client.post(
        "/api/upload",
        files={"file": ("dupes.csv", buf.getvalue(), "text/csv")},
    )
    did = resp.json()["dataset_id"]

    qresp = client.get(f"/api/quality/{did}")
    assert qresp.json()["duplicate_rows"] >= 1


def test_quality_nonexistent_dataset(client):
    resp = client.get("/api/quality/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404
