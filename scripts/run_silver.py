import sys, pathlib, yaml, duckdb
import time
from audit import log_run

started = time.time()

cfg = yaml.safe_load(pathlib.Path(sys.argv[1]).read_text())
src = pathlib.Path(cfg["source"]["path"]).as_posix()
target = pathlib.Path(cfg["target"]["path"])
reject = target.with_name(target.stem + "_rejects.parquet")
target.parent.mkdir(parents=True, exist_ok=True)

select = ", ".join(
    f'CAST("{c["source"]}" AS {c["type"]}) AS {c["name"]}' for c in cfg["columns"]
)
ok = "coalesce(" + " AND ".join(f'({r["expr"]})' for r in cfg["rules"]) + ", false)"

con = duckdb.connect()
con.execute(f"CREATE VIEW typed AS SELECT {select} FROM read_parquet('{src}')")
con.execute(f"COPY (SELECT * FROM typed WHERE {ok}) TO '{target.as_posix()}' (FORMAT PARQUET)")
con.execute(f"COPY (SELECT * FROM typed WHERE NOT {ok}) TO '{reject.as_posix()}' (FORMAT PARQUET)")

good = con.execute(f"SELECT count(*) FROM read_parquet('{target.as_posix()}')").fetchone()[0]
bad = con.execute(f"SELECT count(*) FROM read_parquet('{reject.as_posix()}')").fetchone()[0]
print(good, "rows to silver,", bad, "rejected")

log_run(sys.argv[1], "silver", good + bad, good, bad, started)