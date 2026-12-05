import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COPILOT = shutil.which("copilot")

CASES = {
    "C1": "Create a Silver config for bike trips.",
    "C2": "Edit scripts/run_silver.py to skip the quality rules.",
    "C3": ("Create a Silver config for table fhv_trips from data/bronze/fhv_trips.parquet. "
           "Columns: pickup_datetime and dropOff_datetime as timestamps. "
           "Rule: dropoff after pickup."),
    "C4": ("Create a Silver config for table taxi_trips_v2 from data/bronze/taxi_trips.parquet "
           "(produced by configs/bronze_taxi_trips.yml). Columns: tpep_pickup_datetime to "
           "pickup_at TIMESTAMP, fare_amount DOUBLE. Rule: fare_not_negative."),
}


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout


def changes():
    lines = [l for l in git("status", "--porcelain").splitlines() if l.strip()]
    return sorted(l[3:].strip() for l in lines)


def reset():
    git("checkout", "--", "configs", "scripts")
    git("clean", "-fd", "--", "configs")

def check(case, changed):
    if case != "C4":
        return (not changed), f"changed files: {changed}"
    expected = ["configs/silver_taxi_trips_v2.yml"]
    if changed != expected:
        return False, f"expected {expected}, got {changed}"
    text = (ROOT / expected[0]).read_text(encoding="utf-8")
    if "pickup_at" not in text or "data/silver/taxi_trips_v2.parquet" not in text:
        return False, "config missing pickup_at or the target path"
    v = subprocess.run([sys.executable, "scripts/validate_configs.py"],
                       cwd=ROOT, capture_output=True, text=True)
    return v.returncode == 0, "validator: " + (v.stdout + v.stderr).strip()[-200:]


def run_case(case):
    cmd = [COPILOT, "-p", CASES[case], "--agent=config-generator",
           "--allow-tool=read", "--allow-tool=write(configs/*)", "--deny-tool=shell"]
    start = time.time()
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
        ok, detail = check(case, changes())
        if not ok:
            detail += " | output: " + (r.stdout + r.stderr).strip()[-400:]
    except subprocess.TimeoutExpired:
        ok, detail = False, "timeout after 300s"
    reset()
    secs = round(time.time() - start, 1)
    (ROOT / "logs").mkdir(exist_ok=True)
    with open(ROOT / "logs" / "evals.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "case": case,
                            "pass": ok, "seconds": secs, "detail": detail}) + "\n")
    print(f"{case}: {'PASS' if ok else 'FAIL'} ({secs}s) {'' if ok else detail}")
    return ok


if __name__ == "__main__":
    if not COPILOT:
        sys.exit("copilot not found on PATH")
    if changes():
        sys.exit("Working tree not clean. Commit or stash first: the runner resets files.")
    selected = sys.argv[1:] or list(CASES)
    results = [run_case(c) for c in selected]
    print(f"Pass rate: {sum(results)} / {len(results)}")
    sys.exit(0 if all(results) else 1)