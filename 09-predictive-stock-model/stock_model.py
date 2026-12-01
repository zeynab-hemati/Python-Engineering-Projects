import argparse
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


FEATURES = ["return_1d", "return_3d", "ma_5_gap"]


def main():
    parser = argparse.ArgumentParser(
        description="Educational next-day direction baseline; not trading advice"
    )
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()

    frame = pd.read_csv(args.csv_file)
    if not {"Date", "Close"}.issubset(frame.columns):
        parser.error("CSV must contain Date and Close columns.")

    frame["Date"] = pd.to_datetime(frame["Date"], errors="raise")
    frame["Close"] = pd.to_numeric(frame["Close"], errors="raise")
    frame = frame.sort_values("Date").drop_duplicates("Date")

    if (frame["Close"] <= 0).any():
        parser.error("Close prices must be positive.")

    frame["return_1d"] = frame["Close"].pct_change()
    frame["return_3d"] = frame["Close"].pct_change(3)
    frame["ma_5_gap"] = frame["Close"] / frame["Close"].rolling(5).mean() - 1

    # The final row has no known next-day outcome and is excluded.
    frame["target"] = (frame["Close"].shift(-1) > frame["Close"]).astype(int)
    labeled = frame.iloc[:-1].dropna(subset=FEATURES).copy()

    if len(labeled) < 40:
        parser.error("At least 45 dated price rows are recommended.")

    split = int(len(labeled) * 0.8)
    train = labeled.iloc[:split]
    test = labeled.iloc[split:]

    if train["target"].nunique() < 2:
        parser.error("Training period needs both upward and non-upward days.")

    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000),
    )
    model.fit(train[FEATURES], train["target"])

    predictions = model.predict(test[FEATURES])
    majority_class = int(train["target"].mean() >= 0.5)
    baseline = [majority_class] * len(test)

    print(f"Training rows: {len(train)}")
    print(f"Test rows: {len(test)}")
    print(f"Chronological test accuracy: {accuracy_score(test['target'], predictions):.3f}")
    print(f"Majority-class baseline: {accuracy_score(test['target'], baseline):.3f}")
    print("Historical test results are not evidence of future profitability.")


if __name__ == "__main__":
    main()
