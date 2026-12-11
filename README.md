# Churn prediction pipeline

Run these from the project folder in Anaconda PowerShell Prompt.

```powershell
conda create -n mlops python=3.11 -y   # skip if you already made it
conda activate mlops
pip install -r requirements.txt
python src/get_data.py
python src/train.py
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

OR

```powershell
cd "D:\MLOps\ML Pipeline"
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/get_data.py
.venv\Scripts\python src/train.py
.venv\Scripts\mlflow ui --backend-store-uri sqlite:///mlflow.db 
```

Then open http://localhost:5000 to see the run and the registered model.

## Data validation and versioning

`train.py` checks the data first. To run only the check: `.venv\Scripts\python src/validate.py`

One-time setup for versioning (needs Git):

```powershell
git init
.venv\Scripts\dvc init
.venv\Scripts\dvc add data/churn.csv
git add .
git commit -m "Track data with DVC"
```

## Run the API

Train at least once first, then run from the project folder (Git Bash):

```bash
.venv/Scripts/python -m uvicorn app:app --app-dir src --reload
```

Open http://localhost:8000/docs to try `/predict`.

## Tests and Docker

Train once first. Start Docker Desktop before the Docker commands.

```bash
.venv/Scripts/python -m pytest
.venv/Scripts/python src/export_model.py
docker build -t churn-api .
docker run --rm -p 8000:8000 churn-api
```

## Deploy to AWS

1. In the AWS console (region ap-south-1), open CloudFormation and create a stack from `infra/aws.yml`.
2. In GitHub, add the stack outputs as repository variables: `AWS_ROLE_ARN`, `AWS_REGION`, `EC2_INSTANCE_ID`.
3. Push to `main`. GitHub Actions tests, builds and deploys.

Delete the stack when you finish, to stop charges.

## Drift monitoring

The API logs every prediction. Evidently needs pandas 2, so it has its own environment. Set it up once:

```powershell
py -3.11 -m venv .venv-monitor
.venv-monitor\Scripts\python -m pip install -r requirements-monitoring.txt
```

Then, with the API running locally:

```powershell
.venv\Scripts\python src/simulate.py --drift
.venv-monitor\Scripts\python src/monitor.py
```

Open `reports/drift.html`. For the AWS server, add `--url http://YOUR-IP:8000` to both commands.

## Stages
- [x] Get data, train, track with MLflow
- [x] Data validation and versioning
- [x] FastAPI service
- [x] Docker image and tests
- [ ] CI/CD and deploy to AWS
- [x] Monitoring (data drift)
