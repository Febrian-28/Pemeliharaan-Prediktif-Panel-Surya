"""Preprocessing script for the public PV predictive-maintenance decision subset.

Usage:
    python preprocess.py --input data.csv --output data_prepared.csv

This script:
  - loads the CSV
  - encodes categorical inverter_status
  - scales numeric columns (already in [0,1] but kept for completeness)
  - writes a model-ready CSV
"""

import argparse
import pandas as pd

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="data.csv")
    p.add_argument("--output", default="data_prepared.csv")
    args = p.parse_args()

    df = pd.read_csv(args.input)

    # One-hot encode inverter_status
    if "inverter_status" in df.columns:
        df = pd.get_dummies(df, columns=["inverter_status"], prefix="inv_status")

    # Ensure numeric columns are float (excluding id/label)
    non_num = {"scenario_id", "decision_label"}
    for c in df.columns:
        if c in non_num:
            continue
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # Optional: drop rows with missing values
    df = df.dropna()

    df.to_csv(args.output, index=False)
    print(f"Wrote: {args.output} (rows={len(df)})")

if __name__ == "__main__":
    main()
