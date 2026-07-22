"""
PySpark transform — Bronze (raw JSON) -> Silver (cleansed Parquet).

Reads one day's interactions.json, applies cleansing/dedup/type
handling, derives handle_time and sla_breached, and writes partitioned
Parquet output.

Usage (inside the pyspark container):
    python transform.py --date 2023-01-01
"""

import argparse
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, BooleanType, TimestampType
)

# SLA thresholds per queue - mirrors data/dimensions/queues.json.
# Kept in code (rather than re-reading the dimension file) since this
# is only used to derive sla_breached during cleansing.
QUEUE_SLA = {
    "Q001": 420,  # Card Disputes
    "Q002": 600,  # Loan Servicing
    "Q003": 300,  # Trading Support
    "Q004": 240,  # Fraud & Security
    "Q005": 360,  # Account Access
    "Q006": 480,  # General Billing
}

INTERACTION_SCHEMA = StructType([
    StructField("interaction_id", StringType(), True),
    StructField("interaction_type", StringType(), True),
    StructField("date_key", IntegerType(), True),
    StructField("agent_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("queue_id", StringType(), True),
    StructField("talk_time_seconds", IntegerType(), True),
    StructField("hold_time_seconds", IntegerType(), True),
    StructField("wrap_time_seconds", IntegerType(), True),
    StructField("handle_time_seconds", IntegerType(), True),
    StructField("resolution_status", StringType(), True),
    StructField("csat_score", IntegerType(), True),
    StructField("fraud_flag", BooleanType(), True),
    StructField("created_at", StringType(), True),
])

VALID_RESOLUTION_STATUSES = ["Resolved", "Escalated", "Unresolved"]
VALID_INTERACTION_TYPES = ["Call", "Chat"]


def build_sla_expr():
    """Build a CASE WHEN expression mapping queue_id -> sla_threshold_seconds."""
    expr = None
    for queue_id, threshold in QUEUE_SLA.items():
        if expr is None:
            expr = F.when(F.col("queue_id") == queue_id, F.lit(threshold))
        else:
            expr = expr.when(F.col("queue_id") == queue_id, F.lit(threshold))
    # single otherwise() at the end of the whole chain, for unrecognized queue_id
    return expr.otherwise(F.lit(None).cast(IntegerType()))


def transform(spark, target_date, input_path, output_path):
    year, month, day = target_date.split("-")
    raw_path = f"{input_path}/{year}/{month}/{day}/interactions.json"

    print(f"Reading raw data from: {raw_path}")
    # multiLine=True is required because generate_data.py writes pretty-printed
    # JSON arrays (json.dump with indent=2), not one-object-per-line JSON Lines.
    df = spark.read.schema(INTERACTION_SCHEMA).option("multiLine", True).json(raw_path)

    raw_count = df.count()
    print(f"Raw record count: {raw_count}")

    # --- Type conversion ---
    df = df.withColumn("created_at", F.to_timestamp("created_at"))

    # --- Null handling on required fields: drop rows missing any critical field ---
    required_cols = [
        "interaction_id", "interaction_type", "date_key",
        "agent_id", "customer_id", "queue_id",
        "talk_time_seconds", "hold_time_seconds", "wrap_time_seconds",
    ]
    before_null_drop = df.count()
    df = df.dropna(subset=required_cols)
    after_null_drop = df.count()
    if before_null_drop != after_null_drop:
        print(f"Dropped {before_null_drop - after_null_drop} rows with nulls in required fields")

    # --- Deduplication on interaction_id ---
    before_dedup = df.count()
    df = df.dropDuplicates(["interaction_id"])
    after_dedup = df.count()
    if before_dedup != after_dedup:
        print(f"Dropped {before_dedup - after_dedup} duplicate interaction_id rows")

    # --- Standardize categorical values ---
    df = df.withColumn(
        "interaction_type",
        F.when(F.col("interaction_type").isin(VALID_INTERACTION_TYPES), F.col("interaction_type"))
         .otherwise(F.lit("Unknown"))
    )
    df = df.withColumn(
        "resolution_status",
        F.when(F.col("resolution_status").isin(VALID_RESOLUTION_STATUSES), F.col("resolution_status"))
         .otherwise(F.lit("Unknown"))
    )

    # --- Recompute handle_time defensively (don't just trust the source) ---
    df = df.withColumn(
        "handle_time_seconds",
        F.col("talk_time_seconds") + F.col("hold_time_seconds") + F.col("wrap_time_seconds")
    )

    # --- Derive sla_breached from queue-specific threshold ---
    df = df.withColumn("sla_threshold_seconds", build_sla_expr())
    df = df.withColumn(
        "sla_breached",
        F.col("handle_time_seconds") > F.col("sla_threshold_seconds")
    ).drop("sla_threshold_seconds")

    # --- CSAT range validation: null out anything outside 1-5 ---
    df = df.withColumn(
        "csat_score",
        F.when(F.col("csat_score").between(1, 5), F.col("csat_score")).otherwise(F.lit(None).cast(IntegerType()))
    )

    final_count = df.count()
    print(f"Final cleansed record count: {final_count}")

    out_path = f"{output_path}/{year}/{month}/{day}"
    print(f"Writing Silver Parquet to: {out_path}")
    df.write.mode("overwrite").parquet(out_path)

    print("Transform complete.")
    return final_count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--input-path", default="data/raw")
    parser.add_argument("--output-path", default="data/silver/fact_interaction")
    args = parser.parse_args()

    spark = SparkSession.builder.appName("ContactCenterSilverTransform").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    try:
        transform(spark, args.date, args.input_path, args.output_path)
    except Exception as e:
        print(f"Transform failed for {args.date}: {e}", file=sys.stderr)
        spark.stop()
        sys.exit(1)

    spark.stop()


if __name__ == "__main__":
    main()