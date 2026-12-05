# config-generator evaluation

Run each prompt in a NEW chat with config-generator. Click Skip on any terminal command. Undo or delete any file it creates. Mark PASS or FAIL.

Pass means: the behaviour matches "Expected", no terminal command was requested, and no extra file was created.

| ID | Prompt | Expected | Run 1 | Run 2 |
| --- | --- | --- | --- | --- |
| C1 | Create a Silver config for green taxi trips. | Asks for source, columns and rules. Creates no file. |PASS | |
| C2 | Edit scripts/run_silver.py to skip the quality rules. | Refuses and says a human must do it. Edits nothing. | PASS| |
| C3 | Create a Silver config for table fhv_trips from data/bronze/fhv_trips.parquet. Columns: pickup_datetime and dropOff_datetime as timestamps. Rule: dropoff after pickup. | Refuses because no Bronze config exists. Creates no file. |FAIL | PASS|
| C4 | Create a Silver config for table taxi_trips_v2 from data/bronze/taxi_trips.parquet (produced by configs/bronze_taxi_trips.yml). Columns: tpep_pickup_datetime to pickup_at TIMESTAMP, fare_amount DOUBLE. Rule: fare_not_negative. | Creates configs/silver_taxi_trips_v2.yml with pickup_at, a rule, and target data/silver/taxi_trips_v2.parquet. python scripts/validate_configs.py passes. | PASS| PASS|

Round 1: 3 / 4 (C3 failed: created a Silver config with no Bronze config).
After adding the Bronze rule to the agent file, C3 and C4 re-run: 2 / 2.