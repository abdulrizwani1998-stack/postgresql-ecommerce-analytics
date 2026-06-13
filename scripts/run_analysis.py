"""Run business SQL queries and write outputs/RESULTS.md with EXPLAIN ANALYZE notes."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUERY_DIR = PROJECT_ROOT / "sql" / "queries"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
DB_URL = "postgresql+psycopg2://analyst:analyst@localhost:5433/olist"

MONTHLY_QUERY = (QUERY_DIR / "01_monthly_revenue_trend.sql").read_text(encoding="utf-8")


def query_title(sql: str, fallback: str) -> str:
    match = re.search(r"--\s*(Q\d+\..*)", sql)
    return match.group(1).strip() if match else fallback


def explain_timing(engine, sql: str, label: str) -> str:
    with engine.connect() as conn:
        conn.execute(text("SET search_path TO analytics, public"))
        result = conn.execute(text(f"EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) {sql}"))
        plan = "\n".join(row[0] for row in result)
    timing_match = re.search(r"Execution Time: ([0-9.]+) ms", plan)
    timing = timing_match.group(1) if timing_match else "?"
    return f"**{label}:** {timing} ms\n\n```\n{plan}\n```"


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = create_engine(DB_URL)
    parts = ["# Query results\n"]

    with engine.begin() as conn:
        conn.execute(text("SET search_path TO analytics, public"))
        conn.execute(text("DROP INDEX IF EXISTS analytics.idx_orders_purchase_ts"))
    parts.append("\n## Performance note — monthly revenue aggregation\n")
    parts.append(
        "Same query run twice: first **without** the purchase-date index, then **with** "
        "`idx_orders_purchase_ts` recreated.\n"
    )
    parts.append(explain_timing(engine, MONTHLY_QUERY, "Without index on order_purchase_timestamp"))
    with engine.begin() as conn:
        conn.execute(text("CREATE INDEX idx_orders_purchase_ts ON analytics.orders(order_purchase_timestamp)"))
    parts.append("\n")
    parts.append(explain_timing(engine, MONTHLY_QUERY, "With index on order_purchase_timestamp"))

    for sql_file in sorted(QUERY_DIR.glob("*.sql")):
        sql = sql_file.read_text(encoding="utf-8")
        title = query_title(sql, sql_file.stem)
        with engine.connect() as conn:
            conn.execute(text("SET search_path TO analytics, public"))
            df = pd.read_sql_query(sql, conn)
        print(f"\n{sql_file.name} — {title}\n{df.head()}")
        df.to_csv(OUTPUT_DIR / f"{sql_file.stem}.csv", index=False)
        parts.append(f"\n## {sql_file.name} — {title}\n")
        parts.append(df.to_markdown(index=False))
        parts.append("\n")

    (OUTPUT_DIR / "RESULTS.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"\nWrote {OUTPUT_DIR / 'RESULTS.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
