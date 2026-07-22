import duckdb
# Check data in the raw layer
print("=== Total rows in 2023 ===")
duckdb.sql("SELECT COUNT(*) AS total_rows FROM read_json_auto('data/raw/2023/*/*/*.json')").show()

print("=== Handle time rule violations (2023-01-01) ===")
duckdb.sql("""
    SELECT COUNT(*) AS violations
    FROM read_json_auto('data/raw/2023/01/01/interactions.json')
    WHERE handle_time_seconds != talk_time_seconds + hold_time_seconds + wrap_time_seconds
""").show()

print("=== Sample rows ===")
duckdb.sql("SELECT * FROM read_json_auto('data/raw/2023/01/01/interactions.json') LIMIT 3").show()

#Tranformation and loading into silver layer
print("=== Silver layer sample (2023-01-01) ===")
duckdb.sql("SELECT * FROM read_parquet('data/silver/fact_interaction/2023/01/01/*.parquet') LIMIT 5").show()

print("=== Silver layer SLA breach check ===")
duckdb.sql("""
    SELECT queue_id, COUNT(*) AS total, SUM(CASE WHEN sla_breached THEN 1 ELSE 0 END) AS breaches
    FROM read_parquet('data/silver/fact_interaction/2023/01/01/*.parquet')
    GROUP BY queue_id
    ORDER BY queue_id
""").show()