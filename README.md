
# Enterprise Contact Center Analytics Platform

An end-to-end data engineering pipeline that simulates a financial services contact center — generating synthetic call/chat interaction data, processing it through a medallion architecture (Bronze → Silver → Gold), orchestrating the whole flow with Apache Airflow, and surfacing the results in a Power BI dashboard.

Built as a personal project to add hands-on Airflow and dbt experience alongside genuine professional experience in ETL, SQL, Snowflake, and data validation.

## Why this project

Professional experience already covered ETL, SQL, Snowflake, Control-M, and data validation. The gap was hands-on orchestration and transformation tooling — Apache Airflow, PySpark, and dbt. This project was built specifically to close that gap with a realistic, end-to-end platform rather than isolated tutorials.

## Architecture

```
Faker (Python)
      │
      ▼
Landing — Raw JSON  (data/raw/)
      │
      ▼
Bronze/Silver — PySpark Cleansed Parquet  (data/silver/)
      │
      ▼
PostgreSQL — Staging Tables
      │
      ▼
dbt — Staging → Marts (incremental)
      │
      ▼
Gold — Star Schema (Fact & Dimension Tables)
      │
      ▼
SQL Data Quality Validation Suite
      │
      ▼
Power BI Dashboard
```

Apache Airflow orchestrates the pipeline end-to-end: a daily DAG runs PySpark transformation → Postgres load → dbt run → dbt test, for one date per run, with retries and full backfill support via Airflow's catchup mechanism.

Full architecture notes, data dictionary, and business rules are documented in [`docs/Architecture.md`](docs/Architecture.md), [`docs/DataDictionary.md`](docs/DataDictionary.md), and [`docs/BusinessRules.md`](docs/BusinessRules.md).

## Tech Stack

| Layer | Technology |
|---|---|
| Data generation | Python, Faker |
| Processing | PySpark |
| Storage | Parquet |
| Warehouse | PostgreSQL |
| Transformation | dbt (incremental models) |
| Orchestration | Apache Airflow (LocalExecutor) |
| Validation | SQL + Python |
| Visualization | Power BI |
| Containerization | Docker & Docker Compose |
| Version Control | Git |

## Domain

The dataset simulates a **financial services contact center**: customer calls and chats routed through six queues — Card Disputes, Loan Servicing, Trading Support, Fraud & Security, Account Access, and General Billing — each with its own SLA threshold. This mirrors the kind of omnichannel interaction data used in real banking/brokerage contact centers, without representing any real company's data.

## Star Schema

- **fact_interaction** — one row per call/chat, with talk/hold/wrap/handle time, resolution status, CSAT score, fraud flag, and SLA breach indicator
- **dim_agent** — 150 synthetic agents
- **dim_customer** — 20,000 synthetic customers
- **dim_queue** — 6 queues with SLA thresholds
- **dim_date** — standard calendar dimension

`fact_interaction` is loaded as an **incremental dbt model** (`delete+insert` by date), driven by the date Airflow passes into the run — not a full-refresh on every execution.

## Folder Structure

```
enterprise-contact-center-platform/
    airflow/
        dags/                   # Airflow DAG definitions
        Dockerfile              # Custom image: Airflow + Java + PySpark + dbt
        profiles.yml             # dbt connection profile for the container network
    data/
        raw/                    # Generated JSON (gitignored)
        silver/                 # PySpark-cleansed Parquet (gitignored)
        dimensions/              # Generated dimension JSON (gitignored)
    dbt/
        models/
            staging/            # Thin views over staging tables
            marts/
                dim/             # Dimension tables
                fact/             # Incremental fact table
    docs/
        Architecture.md
        DataDictionary.md
        BusinessRules.md
    pyspark/
        Dockerfile              # Standalone PySpark container (manual/ad-hoc runs)
        transform.py             # Bronze -> Silver transformation logic
    scripts/
        generate_data.py         # Faker-based synthetic data generator
        load_to_postgres.py      # Loads dimensions + Silver Parquet into Postgres staging
        run_validations.py       # Runs the SQL validation suite, reports pass/fail
        check_data.py             # Ad-hoc data inspection via DuckDB
    sql/
        validation/              # Standalone SQL data quality checks
    docker-compose.yml
    requirements.txt
```

## Data Quality Note

The synthetic data generator deliberately injects a small (~2%) fraud-routing anomaly — some fraud-flagged interactions are routed to the wrong queue — specifically so the validation suite has a genuine issue to catch, rather than trivially passing on clean data every time. The validation suite correctly flags this, which is the intended behavior, not a bug in the pipeline.

## Data Quality Validation

Six standalone SQL checks in `sql/validation/`, run via `scripts/run_validations.py`:

1. **Record count reconciliation** — staging vs. Gold counts per date
2. **Duplicate detection** — uniqueness of `interaction_id`
3. **Null checks** — required fields never null
4. **Referential integrity** — every fact row resolves to a valid dimension row
5. **Business rule verification** — handle-time arithmetic, CSAT range, fraud-flag routing, SLA breach logic, valid resolution status
6. **Source-to-target reconciliation** — every staged date makes it into Gold

## Setup

### Prerequisites
- Docker Desktop (with WSL2 backend, on Windows)
- Python 3.12
- Git

### 1. Clone and set up the Python environment
```powershell
git clone https://github.com/Madhumitha-28/enterprise-contact-center-platform.git
cd enterprise-contact-center-platform
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate synthetic data
```powershell
python scripts/generate_data.py --start-date 2023-01-01 --end-date 2023-12-31 --daily-volume 12000
```

### 3. Bring up the stack
```powershell
docker compose up -d postgres airflow-postgres
docker compose run --rm airflow-init
docker compose up -d airflow-webserver airflow-scheduler
```

### 4. Set up the Postgres schema
Run `sql/staging_ddl.sql` against the `contact_center` database (via pgAdmin or `psql`).

### 5. Unpause the DAG
Open `http://localhost:8080` (login `admin`/`admin`), unpause `contact_center_daily_pipeline`. Airflow's catchup will backfill the configured date range automatically.

### 6. Run validations
```powershell
python scripts/run_validations.py
```

### 7. Connect Power BI
Power BI Desktop → Get Data → PostgreSQL → `localhost:5432` / `contact_center` → load `dim_agent`, `dim_customer`, `dim_date`, `dim_queue`, `fact_interaction`.

## Scope Note

The pipeline architecture supports the full 2023–2025 date range via the same DAG and incremental model. Given local compute/thermal constraints, the backfill demonstrated here covers **full year 2023** (365 days) rather than the full 3-year range — the orchestration, incremental loading, and validation logic are identical regardless of range, and scale to the full history the same way.

## Dashboard

Screenshots of the Power BI dashboard:

[Overview dashboard]- (docs\screenshots\Contact center performance dashboard.png)
[SLA breach by queue]- (docs\screenshots\SLA breach by queue.png) 
[Agent performance table]- (docs\screenshots\Agent performance.png) -->

KPIs surfaced: total interaction volume, average handle time, average CSAT, SLA breach rate, volume and SLA performance by queue, daily interaction trend, and an agent performance leaderboard.

## What This Project Demonstrates

- Medallion (Bronze/Silver/Gold) architecture design
- PySpark ETL: schema enforcement, null handling, deduplication, defensive recomputation of derived fields
- dbt: staging/marts layering, incremental models, schema tests, source/ref lineage
- Airflow: DAG design, task dependencies, retries, backfill, containerized custom images
- Docker: multi-service orchestration, container networking, permission/ownership troubleshooting
- SQL-based data quality validation: reconciliation, referential integrity, business rule verification
- BI: star schema modeling, DAX measures, dashboard design

## Resume Summary

**Enterprise Contact Center Analytics Platform**
Designed and built an end-to-end ETL pipeline using Apache Airflow, PySpark, PostgreSQL, dbt, and Python to process synthetic customer interaction data modeled on a financial services contact center. Implemented a medallion (Bronze/Silver/Gold) architecture with incremental dbt models, orchestrated via Airflow with daily scheduling and historical backfill support. Built a 6-check SQL data quality validation suite covering reconciliation, duplicate detection, referential integrity, and business rule verification. Delivered a Power BI dashboard surfacing operational KPIs including SLA compliance, handle time, CSAT, and agent performance.




## Notes
## Generating Data
1. Raw data is not committed to this repo (see .gitignore). To regenerate:
`python scripts/generate_data.py --start-date 2023-01-01 --end-date 2025-12-31 --daily-volume 12000`

2. "Data intentionally includes a ~2% fraud-routing anomaly to validate the pipeline's business rule checks — the validation suite correctly flags these, demonstrating the checks have real detection power rather than trivially always passing."