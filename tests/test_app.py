"""API and data checks. Train the model once before running these."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from pandera.errors import SchemaErrors

import app as api
from app import app
from validate import load_data

client = TestClient(app)


@pytest.fixture(autouse=True)
def temporary_log(tmp_path, monkeypatch):
    # keep test requests out of the real prediction log
    monkeypatch.setattr(api, "LOG_PATH", tmp_path / "predictions.jsonl")


def test_metrics_are_exposed():
    client.post("/predict", json={})
    assert "churn_request_seconds_count" in client.get("/metrics/").text


def test_predictions_are_logged():
    client.post("/predict", json={})
    assert len(client.get("/predictions").json()) == 1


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
