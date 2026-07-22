import duckdb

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