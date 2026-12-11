"""Copy the latest registered model into model/ so Docker can package it."""
import shutil

import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/churn-model/latest")
shutil.rmtree("model", ignore_errors=True)
mlflow.sklearn.save_model(model, "model")
print("Saved model/")
