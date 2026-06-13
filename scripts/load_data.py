"""Load Olist CSVs into PostgreSQL (Docker) and apply schema/views."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

from table_columns import TABLE_COLUMNS

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
SQL_DIR = PROJECT_ROOT / "sql"

DB_URL = "postgresql+psycopg2://analyst:analyst@localhost:5433/olist"

TABLE_MAP = {
    "olist_customers_dataset.csv": "customers",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
}


def ensure_docker() -> None:
    subprocess.run(
        ["docker", "compose", "up", "-d"],
        cwd=PROJECT_ROOT,
        check=True,
    )
    engine = create_engine(DB_URL)
    for _ in range(30):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return
        except Exception:
            time.sleep(2)
    raise RuntimeError("PostgreSQL did not become ready in time.")


def apply_sql(engine, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.execute(text(sql))


def load_csv(engine, csv_name: str, table: str) -> None:
    path = DATA_DIR / csv_name
    if not path.exists():
        raise FileNotFoundError(path)
    cols = TABLE_COLUMNS[csv_name]
    df = pd.read_csv(path, usecols=cols)
    if table == "order_reviews":
        df = df.drop_duplicates(subset=["review_id"], keep="last")
    df.to_sql(table, engine, schema="analytics", if_exists="append", index=False, method="multi", chunksize=5000)
    print(f"Loaded {table}: {len(df):,} rows")


def main() -> int:
    missing = [name for name in TABLE_MAP if not (DATA_DIR / name).exists()]
    if missing:
        print(f"Missing data files: {missing}. Run scripts/get_data.py", file=sys.stderr)
        return 1

    ensure_docker()
    engine = create_engine(DB_URL)

    apply_sql(engine, SQL_DIR / "schema.sql")
    for csv_name, table in TABLE_MAP.items():
        load_csv(engine, csv_name, table)
    apply_sql(engine, SQL_DIR / "views" / "v_orders_enriched.sql")

    with engine.connect() as conn:
        count = conn.execute(text("SELECT COUNT(*) FROM analytics.v_orders_enriched")).scalar()
    print(f"View ready: analytics.v_orders_enriched ({count:,} orders)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
