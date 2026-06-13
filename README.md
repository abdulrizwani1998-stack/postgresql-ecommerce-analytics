# PostgreSQL E-Commerce Analytics — Olist

Enterprise-style **PostgreSQL** analytics on the Olist Brazilian marketplace: a layered **schema**, analyst **view**, six **business SQL queries**, and an **`EXPLAIN ANALYZE`** index comparison — the same business questions as my SQLite portfolio project, rebuilt for Postgres + Docker.

## Problem statement

SQLite is great for portfolios, but hiring teams also want to see **Postgres skills**: schema design, views, indexes, and reading query plans. This repo loads the Olist CSVs into **PostgreSQL 16 (Docker)**, exposes a conformed `v_orders_enriched` view, and answers stakeholder questions in plain SQL files.

## Architecture

```
CSV files (data/)  →  scripts/load_data.py  →  analytics schema (Postgres)
                                                    ├── customers, orders, order_items, ...
                                                    ├── indexes on join + date keys
                                                    └── view v_orders_enriched
sql/queries/*.sql  →  scripts/run_analysis.py  →  outputs/*.csv + RESULTS.md
```

## Headline findings

| Finding | Number |
|---|---|
| Late deliveries average review score | **2.57 / 5** |
| On-time deliveries average review score | **4.30 / 5** |
| Top state by revenue | **São Paulo (SP) — R$ 5.89M** |
| Peak order month | **Nov 2017 — 7,421 orders** |
| Monthly revenue query (no date index) | **419.6 ms** |
| Same query (with date index) | **405.7 ms** |

The index improvement is **modest** here because the view aggregates ~98k orders before the monthly bucketing — an honest result worth discussing in interviews.

## Business questions (SQL files)

1. `01_monthly_revenue_trend.sql` — revenue & MoM growth (`LAG`)
2. `02_revenue_by_state.sql` — top states by revenue & AOV
3. `03_delivery_performance.sql` — on-time rate & avg delivery days by state
4. `04_late_delivery_vs_reviews.sql` — late vs on-time review scores
5. `05_repeat_customer_rate.sql` — repeat rate by acquisition year
6. `06_top_order_months.sql` — busiest months by order count

Full result tables: [`outputs/RESULTS.md`](outputs/RESULTS.md)

## How to run

```bash
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# Requires Docker Desktop running
docker compose up -d

# Data (Kaggle token) — or copy Olist CSVs into data/
.venv\Scripts\python.exe scripts\get_data.py
.venv\Scripts\python.exe scripts\load_data.py
.venv\Scripts\python.exe scripts\run_analysis.py
```

Postgres listens on **localhost:5433** (`analyst` / `analyst`, database `olist`).

## Interview talking points

- **Why a view?** Analysts query `v_orders_enriched` instead of re-joining five tables and re-deriving business rules.
- **Why index `order_purchase_timestamp`?** Time-bucketed reporting filters/sorts on purchase date; `EXPLAIN ANALYZE` shows whether the planner can avoid extra sorts (here the gain is small because the view materialises all orders first).
- **Postgres vs SQLite:** Same SQL patterns (`DATE_TRUNC`, window functions, CTEs) — different deployment story: Dockerised server, schemas, roles, and performance tooling.
- **Data quality:** `order_reviews` deduped on `review_id` before load; canceled orders excluded in the view definition.

## Data source & licence

- **Dataset:** [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle.
- Raw CSVs are git-ignored; query outputs in `outputs/` are committed for reviewers.
