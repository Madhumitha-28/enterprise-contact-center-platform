"""
Load dimensions (JSON) and fact data (Silver Parquet) into Postgres staging tables.

Usage:
    python scripts/load_to_postgres.py --load-dimensions
    python scripts/load_to_postgres.py --date 2023-01-01
"""

import argparse
import json

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

from pipeline_common import load_config, get_db_config, get_logger

config = load_config()
logger = get_logger("load_to_postgres", config)
DB_CONFIG = get_db_config(config)


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def load_dimensions():
    dims_path = config["paths"]["dimensions_data"]
    conn = get_connection()
    cur = conn.cursor()

    with open(f"{dims_path}/agents.json") as f:
        agents = json.load(f)
    with open(f"{dims_path}/customers.json") as f:
        customers = json.load(f)
    with open(f"{dims_path}/queues.json") as f:
        queues = json.load(f)

    logger.info("Loading %d agents...", len(agents))
    cur.execute("TRUNCATE staging.agents")
    execute_values(
        cur,
        "INSERT INTO staging.agents (agent_id, agent_name, team, tenure_months, hire_date) VALUES %s",
        [(a["agent_id"], a["agent_name"], a["team"], a["tenure_months"], a["hire_date"]) for a in agents],
    )

    logger.info("Loading %d customers...", len(customers))
    cur.execute("TRUNCATE staging.customers")
    execute_values(
        cur,
        "INSERT INTO staging.customers (customer_id, account_type, account_tenure_months, region) VALUES %s",
        [(c["customer_id"], c["account_type"], c["account_tenure_months"], c["region"]) for c in customers],
    )

    logger.info("Loading %d queues...", len(queues))
    cur.execute("TRUNCATE staging.queues")
    execute_values(
        cur,
        "INSERT INTO staging.queues (queue_id, queue_name, sla_threshold_seconds) VALUES %s",
        [(q["queue_id"], q["queue_name"], q["sla_threshold_seconds"]) for q in queues],
    )

    conn.commit()
    cur.close()
    conn.close()
    logger.info("Dimensions loaded successfully.")


def load_fact_for_date(target_date):
    year, month, day = target_date.split("-")
    silver_path = config["paths"]["silver_data"]
    parquet_path = f"{silver_path}/{year}/{month}/{day}"

    logger.info("Reading Silver Parquet from: %s", parquet_path)
    df = pd.read_parquet(parquet_path)
    logger.info("Loaded %d rows from Parquet", len(df))

    conn = get_connection()
    cur = conn.cursor()

    date_key = int(f"{year}{month}{day}")
    logger.info("Deleting existing staging rows for date_key=%d (idempotent reload)...", date_key)
    cur.execute("DELETE FROM staging.fact_interaction WHERE date_key = %s", (date_key,))

    records = [
        (
            row.interaction_id, row.interaction_type, int(row.date_key),
            row.agent_id, row.customer_id, row.queue_id,
            int(row.talk_time_seconds), int(row.hold_time_seconds), int(row.wrap_time_seconds),
            int(row.handle_time_seconds), row.resolution_status,
            None if pd.isna(row.csat_score) else int(row.csat_score),
            bool(row.fraud_flag), bool(row.sla_breached), row.created_at.to_pydatetime(),
        )
        for row in df.itertuples(index=False)
    ]

    logger.info("Inserting %d rows into staging.fact_interaction...", len(records))
    execute_values(
        cur,
        """INSERT INTO staging.fact_interaction
           (interaction_id, interaction_type, date_key, agent_id, customer_id, queue_id,
            talk_time_seconds, hold_time_seconds, wrap_time_seconds, handle_time_seconds,
            resolution_status, csat_score, fraud_flag, sla_breached, created_at)
           VALUES %s""",
        records,
    )

    conn.commit()
    cur.close()
    conn.close()
    logger.info("Fact data loaded successfully for %s.", target_date)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--load-dimensions", action="store_true")
    parser.add_argument("--date", help="YYYY-MM-DD")
    args = parser.parse_args()

    try:
        if args.load_dimensions:
            load_dimensions()
        if args.date:
            load_fact_for_date(args.date)
        if not args.load_dimensions and not args.date:
            parser.print_help()
    except Exception:
        logger.exception("Load failed")
        raise


if __name__ == "__main__":
    main()