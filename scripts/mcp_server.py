import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("medallion-demo")
ROOT = Path(__file__).resolve().parent.parent


@mcp.tool()
def last_runs(n: int = 5, layer: str = "") -> list[dict]:
    """Return the last n pipeline runs from the audit log (read-only).
    Optional layer filter: 'bronze' or 'silver'."""
    log = ROOT / "logs" / "runs.jsonl"
    if not log.exists():
        return []
    lines = log.read_text(encoding="utf-8").splitlines()
    runs = [json.loads(line) for line in lines]
    if layer:
        runs = [r for r in runs if r["layer"] == layer]
    return runs[-n:]


@mcp.tool()
def list_configs() -> list[str]:
    """List the pipeline config files (read-only)."""
    return sorted(p.name for p in (ROOT / "configs").glob("*.yml"))


if __name__ == "__main__":
    mcp.run()