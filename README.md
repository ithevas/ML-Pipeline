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

## Stages
- [x] Get data, train, track with MLflow
- [x] Data validation and versioning
- [ ] FastAPI service
- [ ] Docker image and tests
- [ ] CI/CD and deploy to AWS
- [ ] Monitoring
