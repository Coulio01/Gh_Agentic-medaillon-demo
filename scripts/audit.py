import json
import time
from datetime import datetime, timezone
from pathlib import Path


def log_run(config, layer, rows_in, rows_out, rows_rejected=0, started=None):
    Path("logs").mkdir(exist_ok=True)
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": config,
        "layer": layer,
        "rows_in": rows_in,
        "rows_out": rows_out,
        "rows_rejected": rows_rejected,
        "seconds": round(time.time() - started, 2) if started else None,
    }
    with open("logs/runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")