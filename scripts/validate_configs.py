import sys, pathlib, yaml

REQUIRED = ["table", "layer", "source", "target", "columns", "rules"]
errors = []

for path in sorted(pathlib.Path("configs").glob("silver_*.yml")):
    cfg = yaml.safe_load(path.read_text()) or {}
    for key in REQUIRED:
        if key not in cfg:
            errors.append(f"{path.name}: missing '{key}'")
    if cfg.get("layer") != "silver":
        errors.append(f"{path.name}: layer must be 'silver'")
    if not cfg.get("rules"):
        errors.append(f"{path.name}: needs at least one quality rule")
    for col in cfg.get("columns", []):
        for k in ("source", "name", "type"):
            if k not in col:
                errors.append(f"{path.name}: column missing '{k}': {col}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("All Silver configs valid")