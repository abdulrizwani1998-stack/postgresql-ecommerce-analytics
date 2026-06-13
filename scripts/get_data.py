"""Download Olist CSVs from Kaggle into ./data."""
from __future__ import annotations

import sys
from pathlib import Path

DATASET = "olistbr/brazilian-ecommerce"
FILES = [
    "olist_customers_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
]
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if all((DATA_DIR / f).exists() for f in FILES):
        print("Data already present.")
        return 0
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except OSError as exc:
        print(f"Kaggle credentials missing: {exc}", file=sys.stderr)
        return 1
    api = KaggleApi()
    api.authenticate()
    api.dataset_download_files(DATASET, path=str(DATA_DIR), unzip=True)
    missing = [f for f in FILES if not (DATA_DIR / f).exists()]
    if missing:
        print(f"Missing: {missing}", file=sys.stderr)
        return 1
    print("Download complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
