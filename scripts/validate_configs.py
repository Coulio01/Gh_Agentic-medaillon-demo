import glob
import sys
import yaml

REQUIRED = ["table", "layer", "source", "target", "columns", "rules"]
errors = []

bronze_targets = set()
for f in glob.glob("configs/bronze_*.yml"):
    cfg = yaml.safe_load(open(f)) or {}
    bronze_targets.add((cfg.get("target") or {}).get("path"))

for f in sorted(glob.glob("configs/silver_*.yml")):
    cfg = yaml.safe_load(open(f)) or {}
    for key in REQUIRED:
        if key not in cfg:
            errors.append(f"{f}: missing '{key}'")
    if cfg.get("layer") != "silver":
        errors.append(f"{f}: layer must be 'silver'")
    if not cfg.get("rules"):
        errors.append(f"{f}: needs at least one quality rule")
    for c in cfg.get("columns") or []:
        if not all(k in c for k in ("source", "name", "type")):
            errors.append(f"{f}: column needs source, name and type")
    src = cfg.get("source")
    if isinstance(src, dict):
        src = src.get("path")
    if src not in bronze_targets:
        errors.append(f"{f}: source '{src}' is not produced by any Bronze config")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("All Silver configs valid")