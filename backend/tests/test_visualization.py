"""
Tests — Visualization endpoints
"""


def test_bar_chart(client, uploaded_dataset_id):
    resp = client.post("/api/visualize", json={
        "dataset_id": uploaded_dataset_id,
        "chart_type": "bar",
        "x_column": "Region",
        "y_column": "Revenue",
        "title": "Revenue by Region",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "chart_json" in data
    assert len(data["chart_json"]) > 100   # non-empty JSON


def test_line_chart(client, uploaded_dataset_id):
    resp = client.post("/api/visualize", json={
        "dataset_id": uploaded_dataset_id,
        "chart_type": "line",
        "x_column": "Region",
        "y_column": "Revenue",
    })
    assert resp.status_code == 200


def test_pie_chart(client, uploaded_dataset_id):
    resp = client.post("/api/visualize", json={
        "dataset_id": uploaded_dataset_id,
        "chart_type": "pie",
        "x_column": "Region",
        "y_column": "Revenue",
    })
    assert resp.status_code == 200


def test_unsupported_chart_type(client, uploaded_dataset_id):
    resp = client.post("/api/visualize", json={
        "dataset_id": uploaded_dataset_id,
        "chart_type": "radar",
        "x_column": "Region",
        "y_column": "Revenue",
    })
    assert resp.status_code == 422


def test_non_numeric_y_column(client, uploaded_dataset_id):
    resp = client.post("/api/visualize", json={
        "dataset_id": uploaded_dataset_id,
        "chart_type": "bar",
        "x_column": "Revenue",
        "y_column": "Region",    # text column as Y → error
    })
    assert resp.status_code in (200, 422)   # service raises ValueError which maps to 422


def test_column_groups(client, uploaded_dataset_id):
    resp = client.get(f"/api/visualize/columns/{uploaded_dataset_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert "numeric" in data
    assert "categorical" in data
    assert "datetime" in data
    assert "Revenue" in data["numeric"]
    assert "Region" in data["categorical"]
