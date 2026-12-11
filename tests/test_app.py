"""API and data checks. Train the model once before running these."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from pandera.errors import SchemaErrors

from app import app
from validate import load_data

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_predict_returns_a_probability():
    body = client.post("/predict", json={}).json()
    assert 0 <= body["churn_probability"] <= 1


def test_predict_rejects_unknown_contract():
    assert client.post("/predict", json={"Contract": "Weekly"}).status_code == 422


def test_validation_catches_bad_data(tmp_path):
    df = pd.read_csv("data/churn.csv")
    df.loc[0, "tenure"] = -5
    bad_file = tmp_path / "bad.csv"
    df.to_csv(bad_file, index=False)
    with pytest.raises(SchemaErrors):
        load_data(bad_file)
