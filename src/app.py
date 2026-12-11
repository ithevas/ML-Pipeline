"""Serve churn predictions from the model in the MLflow registry."""
import json
import os
import time
from pathlib import Path
from typing import Literal

import mlflow
import pandas as pd
from fastapi import FastAPI, Request
from prometheus_client import Histogram, make_asgi_app
from pydantic import BaseModel, Field

mlflow.set_tracking_uri("sqlite:///mlflow.db")
# Docker sets MODEL_URI to the exported model/ folder
model = mlflow.sklearn.load_model(os.getenv("MODEL_URI", "models:/churn-model/latest"))

YesNo = Literal["Yes", "No"]
Internet = Literal["Yes", "No", "No internet service"]


class Customer(BaseModel):
    gender: Literal["Female", "Male"] = "Female"
    SeniorCitizen: Literal[0, 1] = 0
    Partner: YesNo = "No"
    Dependents: YesNo = "No"
    tenure: int = Field(2, ge=0, le=100)
    PhoneService: YesNo = "Yes"
    MultipleLines: Literal["Yes", "No", "No phone service"] = "No"
    InternetService: Literal["DSL", "Fiber optic", "No"] = "Fiber optic"
    OnlineSecurity: Internet = "No"
    OnlineBackup: Internet = "No"
    DeviceProtection: Internet = "No"
    TechSupport: Internet = "No"
    StreamingTV: Internet = "No"
    StreamingMovies: Internet = "No"
    Contract: Literal["Month-to-month", "One year", "Two year"] = "Month-to-month"
    PaperlessBilling: YesNo = "Yes"
    PaymentMethod: Literal[
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ] = "Electronic check"
    MonthlyCharges: float = Field(70.7, gt=0)
    TotalCharges: float = Field(151.65, ge=0)


LOG_PATH = Path("logs/predictions.jsonl")

REQUEST_SECONDS = Histogram("churn_request_seconds", "Request time", ["path", "status"])
PROBABILITY = Histogram(
    "churn_probability", "Predicted churn probability", buckets=[i / 10 for i in range(1, 11)]
)

app = FastAPI(title="Churn API")
app.mount("/metrics", make_asgi_app())


@app.middleware("http")
async def record_request(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    path = request.url.path
    if path in ("/predict", "/health", "/predictions"):  # fixed list keeps labels small
        REQUEST_SECONDS.labels(path, response.status_code).observe(time.perf_counter() - start)
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(customer: Customer):
    row = pd.DataFrame([customer.model_dump()])
    probability = float(model.predict_proba(row)[0, 1])
    PROBABILITY.observe(probability)
    result = {"churn_probability": round(probability, 3), "will_churn": probability >= 0.5}
    LOG_PATH.parent.mkdir(exist_ok=True)
    with LOG_PATH.open("a") as log:
        log.write(json.dumps(customer.model_dump() | result) + "\n")
    return result


@app.get("/predictions")
def predictions(limit: int = 1000):
    """The most recent logged requests, used by src/monitor.py."""
    if not LOG_PATH.exists() or limit < 1:
        return []
    return [json.loads(line) for line in LOG_PATH.read_text().splitlines()[-limit:]]
