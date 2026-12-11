"""Send sample customers to the API so there is traffic to monitor."""
import argparse
import json
from urllib.request import Request, urlopen

from validate import load_data

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://localhost:8000")
parser.add_argument("--rows", type=int, default=200)
parser.add_argument("--drift", action="store_true", help="send unusual customers")
args = parser.parse_args()

sample = load_data().drop(columns=["customerID", "Churn"]).sample(args.rows)
if args.drift:
    # New, expensive, month-to-month customers
    sample["tenure"] = 1
    sample["Contract"] = "Month-to-month"
    sample["MonthlyCharges"] = sample["MonthlyCharges"] * 1.5
    sample["TotalCharges"] = sample["MonthlyCharges"]

url = f"{args.url.rstrip('/')}/predict"
for row in sample.to_dict(orient="records"):
    request = Request(url, json.dumps(row).encode(), {"Content-Type": "application/json"})
    urlopen(request, timeout=30).close()
print(f"Sent {len(sample)} requests to {url}")
