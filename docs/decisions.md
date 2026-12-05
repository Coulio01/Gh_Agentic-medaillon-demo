# Decisions

- Timestamp columns in Silver end with `_at` (pickup_at, dropoff_at).
- Distance columns carry the unit in the name (trip_distance_miles).
- The Silver target path is `data/silver/<table>.parquet`. Rejects go to `<table>_rejects.parquet`.
- Every Silver config has at least one quality rule that uses output column names.
- Bronze configs live in `configs/bronze_<table>.yml`, one per source table.
- Never create a Silver config unless the matching Bronze config already exists in `configs/`. Ask the human to create the Bronze config first.