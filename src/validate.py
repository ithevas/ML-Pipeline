"""Load the churn data and stop early if it looks wrong."""
import pandas as pd
import pandera.pandas as pa

schema = pa.DataFrameSchema(
    {
        "customerID": pa.Column(str, unique=True),
        "SeniorCitizen": pa.Column(int, pa.Check.isin([0, 1])),
        "tenure": pa.Column(int, pa.Check.in_range(0, 100)),
        "MonthlyCharges": pa.Column(float, pa.Check.gt(0)),
        "TotalCharges": pa.Column(float, pa.Check.ge(0)),
        "Contract": pa.Column(str, pa.Check.isin(["Month-to-month", "One year", "Two year"])),
        "Churn": pa.Column(str, pa.Check.isin(["Yes", "No"])),
    }
)


def load_data(path="data/churn.csv"):
    df = pd.read_csv(path)
    # TotalCharges is text in the file and blank for brand-new customers
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
    # lazy=True reports every problem at once, not just the first
    return schema.validate(df, lazy=True)


if __name__ == "__main__":
    print(f"Data OK: {len(load_data())} rows")
