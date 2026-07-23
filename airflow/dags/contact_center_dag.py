from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = "/opt/airflow/project"

default_args = {
    "owner": "madhu",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="contact_center_daily_pipeline",
    default_args=default_args,
    description="Daily Bronze->Silver->Gold pipeline for contact center interactions",
    schedule_interval="@daily",
    start_date=datetime(2023, 1, 1),
    end_date=datetime(2025, 12, 31),
    catchup=True,
    max_active_runs=4,
    tags=["contact-center", "etl"],
) as dag:

    pyspark_transform = BashOperator(
        task_id="pyspark_transform",
        bash_command=(
            f"cd {PROJECT_DIR} && "
            "python pyspark/transform.py --date {{ ds }}"
        ),
    )

    load_to_postgres = BashOperator(
        task_id="load_to_postgres",
        bash_command=(
            f"cd {PROJECT_DIR} && "
            "DB_HOST=postgres python scripts/load_to_postgres.py --date {{ ds }}"
        ),
    )

    # {{ ds_nodash }} is Airflow's built-in macro for the execution date as
    # YYYYMMDD (e.g. 20230101) - matches the date_key format used throughout
    # the star schema. This gets passed into dbt as a variable so the
    # incremental fact_interaction model only processes this one partition.
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=(
            "cd " + PROJECT_DIR + "/dbt && "
            "DBT_PROFILES_DIR=" + PROJECT_DIR + "/airflow "
            "dbt run --vars '{\"run_date_key\": {{ ds_nodash }}}'"
        ),
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=(
            f"cd {PROJECT_DIR}/dbt && "
            f"DBT_PROFILES_DIR={PROJECT_DIR}/airflow dbt test"
        ),
    )

    pyspark_transform >> load_to_postgres >> dbt_run >> dbt_test