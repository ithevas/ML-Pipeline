# Customer Churn Prediction: End-to-End ML Pipeline

[![CI](https://github.com/ithevas/ML-Pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/ithevas/ML-Pipeline/actions/workflows/ci.yml)

Predicts whether a telecom customer will leave, using the public IBM Telco churn dataset. The focus is the pipeline around the model: validation, tracking, testing, deployment and monitoring.

## Architecture

```mermaid
flowchart LR
    A[Telco CSV] --> B[Pandera validation]
    B --> C[scikit-learn training]
    C --> D[MLflow tracking and registry]
    D --> E[FastAPI in Docker]
    E --> F[ECR and EC2 on AWS]
    F --> G[Prediction log]
    G --> H[Evidently drift report]
```

On every push to `main`, GitHub Actions trains the model, runs the tests, builds the image, pushes it to ECR and restarts the container on EC2.

## Tools and why

| Area | Tool | Why |
|---|---|---|
| Data validation | Pandera | Stops training early on bad data |
| Data versioning | DVC | Tracks the dataset version without storing the CSV in Git |
| Experiment tracking | MLflow | Compares runs and keeps a model registry |
| Serving | FastAPI | Input validation and interactive docs |
| Packaging | Docker | The API runs the same way locally and on AWS |
| CI/CD | GitHub Actions | Signs in to AWS with OIDC, so no stored access keys |
| Infrastructure | CloudFormation | Creates and deletes the AWS resources as one stack |
| Monitoring | Evidently | Compares incoming requests with the training data |

## Results

Logistic regression on a 20% hold-out set:

| Metric | Default | `class_weight="balanced"` (current) |
|---|---|---|
| ROC AUC | 0.84 | 0.84 |
| F1 | 0.60 | 0.61 |
| Accuracy | 0.81 | 0.74 |

Balancing the classes catches more churners at the cost of more false alarms.

## Run locally

Needs Python 3.11, and Docker Desktop for the container. Commands are for PowerShell.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/get_data.py
.venv\Scripts\python src/train.py
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app:app --app-dir src
```

API docs: http://localhost:8000/docs

MLflow UI: `.venv\Scripts\mlflow ui --backend-store-uri sqlite:///mlflow.db`

### Docker

```powershell
.venv\Scripts\python src/export_model.py
docker build -t churn-api .
docker run --rm -p 8000:8000 churn-api
```

## Data versioning

The dataset is tracked in `data/churn.csv.dvc`. No DVC remote is set up, so a fresh clone downloads the CSV with `src/get_data.py`.

## Drift monitoring

Evidently runs in its own environment because the version used here does not import with pandas 3.

```powershell
py -3.11 -m venv .venv-monitor
.venv-monitor\Scripts\python -m pip install -r requirements-monitoring.txt
```

With the API running:

```powershell
.venv\Scripts\python src/simulate.py --drift
.venv-monitor\Scripts\python src/monitor.py
start reports\drift.html
```

For a deployed server, add `--url http://SERVER-IP:8000` to both Python commands.

## Traffic and latency monitoring

Prometheus collects metrics from `/metrics` and Grafana charts them. This stack runs locally.

```powershell
.venv\Scripts\python src/export_model.py
docker compose up --build -d
.venv\Scripts\python src/simulate.py
```

Open http://localhost:3000 (first login `admin` / `admin`), then **Dashboards > Churn API**. Stop with `docker compose down`.

## Deploy to AWS

1. Push to GitHub and copy the output of the **Show AWS sign-in subject** step.
2. In CloudFormation (ap-south-1), create a stack with new resources from `infra/aws.yml`.
3. Add the stack outputs as GitHub Actions variables: `AWS_ROLE_ARN`, `AWS_REGION`, `EC2_INSTANCE_ID`.
4. Re-run the workflow.

The security group allows port 8000 from one IP address only, because the API has no authentication. Delete the stack when finished to stop charges.

## Limitations and next steps

- Drift checks are run by hand and send no alerts.
- The model is retrained in CI; there is no approval gate on its metrics.
- Add authentication and HTTPS before any public use.
