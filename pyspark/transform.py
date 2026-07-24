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

sys.path.insert(0, "scripts")  # so pipeline_common is importable from pyspark/

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, BooleanType
)

from pipeline_common import load_config, get_logger

config = load_config()
logger = get_logger("transform", config)

# SLA thresholds now come from config/pipeline_config.yaml instead of being
# hardcoded here - editing the config is enough to change SLA policy.
QUEUE_SLA = {q["queue_id"]: q["sla_threshold_seconds"] for q in config["queues"]}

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
    expr = None
    for queue_id, threshold in QUEUE_SLA.items():
        if expr is None:
            expr = F.when(F.col("queue_id") == queue_id, F.lit(threshold))
        else:
            expr = expr.when(F.col("queue_id") == queue_id, F.lit(threshold))
    return expr.otherwise(F.lit(None).cast(IntegerType()))


def transform(spark, target_date, input_path, output_path):
    year, month, day = target_date.split("-")
    raw_path = f"{input_path}/{year}/{month}/{day}/interactions.json"

    logger.info("Reading raw data from: %s", raw_path)
    df = spark.read.schema(INTERACTION_SCHEMA).option("multiLine", True).json(raw_path)

    raw_count = df.count()
    logger.info("Raw record count: %d", raw_count)

    df = df.withColumn("created_at", F.to_timestamp("created_at"))

    required_cols = [
        "interaction_id", "interaction_type", "date_key",
        "agent_id", "customer_id", "queue_id",
        "talk_time_seconds", "hold_time_seconds", "wrap_time_seconds",
    ]
    before_null_drop = df.count()
    df = df.dropna(subset=required_cols)
    after_null_drop = df.count()
    if before_null_drop != after_null_drop:
        logger.warning(
            "Dropped %d rows with nulls in required fields",
            before_null_drop - after_null_drop,
        )

    before_dedup = df.count()
    df = df.dropDuplicates(["interaction_id"])
    after_dedup = df.count()
    if before_dedup != after_dedup:
        logger.warning(
            "Dropped %d duplicate interaction_id rows",
            before_dedup - after_dedup,
        )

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

    df = df.withColumn(
        "handle_time_seconds",
        F.col("talk_time_seconds") + F.col("hold_time_seconds") + F.col("wrap_time_seconds")
    )

    df = df.withColumn("sla_threshold_seconds", build_sla_expr())
    df = df.withColumn(
        "sla_breached",
        F.col("handle_time_seconds") > F.col("sla_threshold_seconds")
    ).drop("sla_threshold_seconds")

    df = df.withColumn(
        "csat_score",
        F.when(F.col("csat_score").between(1, 5), F.col("csat_score")).otherwise(F.lit(None).cast(IntegerType()))
    )

    final_count = df.count()
    logger.info("Final cleansed record count: %d", final_count)

    out_path = f"{output_path}/{year}/{month}/{day}"
    logger.info("Writing Silver Parquet to: %s", out_path)
    df.write.mode("overwrite").parquet(out_path)

    logger.info("Transform complete for %s.", target_date)
    return final_count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--input-path", default=config["paths"]["raw_data"])
    parser.add_argument("--output-path", default=config["paths"]["silver_data"])
    args = parser.parse_args()

    spark = SparkSession.builder.appName("ContactCenterSilverTransform").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    try:
        transform(spark, args.date, args.input_path, args.output_path)
    except Exception:
        logger.exception("Transform failed for %s", args.date)
        spark.stop()
        sys.exit(1)

    spark.stop()


if __name__ == "__main__":
    main()