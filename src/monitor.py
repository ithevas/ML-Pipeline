"""Compare the data the API has received with the training data (data drift)."""
import argparse
import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

from validate import load_data

parser = argparse.ArgumentParser()
parser.add_argument("--url", help="API address; without it, the local log is read")
args = parser.parse_args()

if args.url:
    with urlopen(f"{args.url.rstrip('/')}/predictions", timeout=30) as response:
        rows = json.load(response)
else:
    log = Path("logs/predictions.jsonl")
    rows = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

if len(rows) < 50:
    raise SystemExit(f"Only {len(rows)} predictions logged. Send at least 50 first.")

reference = load_data().drop(columns=["customerID", "Churn"])
current = pd.DataFrame(rows)[reference.columns]

Path("reports").mkdir(exist_ok=True)
Report([DataDriftPreset()]).run(current, reference).save_html("reports/drift.html")
print(f"Compared {len(current)} predictions. Open reports/drift.html")
