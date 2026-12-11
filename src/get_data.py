"""Download the IBM Telco customer churn dataset into data/."""
from pathlib import Path
from urllib.request import urlretrieve

URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
OUT = Path("data/churn.csv")

OUT.parent.mkdir(exist_ok=True)
urlretrieve(URL, OUT)
print(f"Saved {OUT}")
