import io
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

SAMPLE_CSV = b"""age,salary,department,score
25,50000,Engineering,88
30,75000,Marketing,72
35,90000,Engineering,95
28,,Sales,
40,120000,Engineering,91
25,50000,Engineering,88
"""


def csv_file(content: bytes = SAMPLE_CSV, name: str = "test.csv"):
    return {"file": (name, io.BytesIO(content), "text/csv")}


def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "running"


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_profile():
    r = client.post("/upload/profile", files=csv_file())
    assert r.status_code == 200
    body = r.json()
    assert body["rows"] == 6
    assert body["columns"] == 4
    assert any(c["name"] == "salary" for c in body["column_summaries"])


def test_insights():
    r = client.post("/analyze/insights", files=csv_file())
    assert r.status_code == 200
    body = r.json()
    assert "insights" in body
    assert isinstance(body["insights"], list)


def test_correlation_heatmap():
    r = client.post("/visualize/correlation", files=csv_file())
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"


def test_distribution_numeric():
    r = client.post("/visualize/distribution?column=age", files=csv_file())
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"


def test_distribution_categorical():
    r = client.post("/visualize/distribution?column=department", files=csv_file())
    assert r.status_code == 200


def test_missing_chart():
    r = client.post("/visualize/missing", files=csv_file())
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"


def test_unsupported_file_type():
    r = client.post("/upload/profile", files={"file": ("data.json", io.BytesIO(b"{}"), "application/json")})
    assert r.status_code == 400
