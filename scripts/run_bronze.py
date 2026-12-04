import sys, pathlib, urllib.request, yaml, duckdb
import time
from audit import log_run

started = time.time()

cfg = yaml.safe_load(pathlib.Path(sys.argv[1]).read_text())
target = pathlib.Path(cfg["target"]["path"])
target.parent.mkdir(parents=True, exist_ok=True)
limit = cfg.get("options", {}).get("row_limit", 100000)

raw = pathlib.Path("data/raw") / pathlib.Path(cfg["source"]["path"]).name
raw.parent.mkdir(parents=True, exist_ok=True)
if not raw.exists():
    urllib.request.urlretrieve(cfg["source"]["path"], raw)

con = duckdb.connect()
con.execute(f"""
    COPY (SELECT *, current_timestamp AS _loaded_at
          FROM read_parquet('{raw.as_posix()}') LIMIT {limit})
    TO '{target.as_posix()}' (FORMAT PARQUET)
""")
n = con.execute(f"SELECT count(*) FROM read_parquet('{target.as_posix()}')").fetchone()[0]
print(n, "rows written to", target)
log_run(sys.argv[1], "bronze", n, n, 0, started)