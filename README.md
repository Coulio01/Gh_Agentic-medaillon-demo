# Agentic medallion demo

A small, free, local **Bronze to Silver data pipeline driven by YAML configs**, with **governed GitHub Copilot agents** that write and review those configs. Every change goes through a pull request, an automated check and a human merge.

It is both a portfolio project and the hands-on lab for the GitHub Copilot (GH-300) and Agentic AI Developer (GH-600) certifications.

**Stack:** Python, DuckDB, Parquet, YAML, GitHub Actions, VS Code with GitHub Copilot, GitHub Copilot CLI, GitHub Agentic Workflows. Cost: zero (public repo, GitHub Free, Copilot Free).

## Architecture

```mermaid
flowchart TB
    subgraph P["Data pipeline"]
        direction LR
        A["NYC taxi Parquet"] -->|run_bronze.py| B[("Bronze")]
        B -->|"run_silver.py + rules"| C[("Silver")]
        C -.->|failed rows| D[("_rejects")]
    end
    Y["YAML configs"] -->|drive| P
    G["config-generator agent"] -->|drafts| Y
    G -->|"handoff button"| V["config-reviewer agent"]
    Y -->|pull request| K{"validate check + protect-main"}
    K -->|"green + human merge"| M["main"]
```

The idea: **scripts decide facts, agents handle judgment, and hard controls keep both safe.** The scripts are generic and read their behaviour from the config, so an agent only has to write a small, reviewable YAML file instead of code.

## Demo

One evaluation case, run from the terminal: the runner calls the Copilot CLI, the config-generator agent writes a Silver config, and the validator checks it. The real run takes about 45 seconds; the wait is cut in this clip.

![Demo: one evaluation case passing](docs/demo.gif)

## What each part does

| Part | What it is |
|---|---|
| `configs/*.yml` | One Bronze or Silver config per table: source, target, typed and renamed columns, quality rules |
| `scripts/run_bronze.py`, `run_silver.py` | Generic runners: read a config, move the data with DuckDB, reject rows that fail a rule instead of deleting them |
| `scripts/validate_configs.py` | Deterministic checks: required keys, at least one rule, and every Silver source is produced by a Bronze config |
| `scripts/audit.py`, `logs/runs.jsonl` | One JSON line per run: rows in, rows out, rows rejected, seconds |
| `scripts/mcp_server.py` | Read-only MCP server with two tools (`last_runs`, `list_configs`) |
| `.github/agents/config-generator.agent.md` | Custom Copilot agent that writes Silver configs, only under `configs/`, and asks when input is missing |
| `.github/agents/config-reviewer.agent.md` | Read-only custom agent that answers APPROVE or CHANGES REQUESTED |
| `.github/copilot-instructions.md`, `docs/decisions.md` | The agents' memory: conventions in files that change only through a PR |
| `evals/config-generator.md`, `scripts/run_evals.py` | Four fixed test prompts for the generator, run automatically with the Copilot CLI |
| `.github/workflows/silver-drafter.md` | An agentic workflow that drafts a Silver config as a draft PR (built and compiled, see the findings below) |

Results on the sample data: 100,000 Bronze rows, 96,791 kept in Silver, 3,209 rejected by the quality rules.

## Controls, from soft to hard

- **Soft (instructions):** agent rules, memory files. They produce predictable behaviour, but an agent can still ignore them. In testing, the same prompt gave different results.
- **Hard (enforced):** the `validate` check on every PR, the `protect-main` ruleset (PR required, required status check, no force push, empty bypass list), Copilot CLI permission flags in the evaluation runner (`--allow-tool=write(configs/*)`, `--deny-tool=shell`), the sandbox and safe outputs of the agentic workflow, `CODEOWNERS`, and minimal workflow permissions (`contents: read`).

## Evidence

**The check blocks a bad config.** A PR with a Silver config without rules fails `validate`, and the merge is blocked.

![A failed validate check](docs/screenshots/08-pr-blocked.png)

**The main branch is protected** by a ruleset that even the owner cannot bypass.

![The protect-main ruleset](docs/screenshots/08-ruleset.png)

**The agent is tested automatically.** The runner calls the Copilot CLI for four fixed prompts (missing input, out-of-scope edit, missing Bronze config, normal case) and checks each result with code.

![Evaluation runner, 4 of 4](docs/screenshots/16-eval-4of4.png)

**The Copilot CLI runs the agent from the terminal.**

![Copilot CLI](docs/screenshots/16-cli-login.png)

**A GitHub Agentic Workflow with safe outputs.** The agent job is read-only. Detection and safe_outputs are separate jobs.

![Agentic workflow run](docs/screenshots/17-run-graph.png)

**CODEOWNERS is valid.**

![CODEOWNERS valid](docs/screenshots/18-codeowners-valid.png)

## Findings (what testing showed)

- Agents are not deterministic. A rule that must always hold needs a hard gate, which is why the Silver-to-Bronze check moved into `validate_configs.py`.
- An ambiguous rule caused flaky results. Changing the rule to compare target paths instead of file names fixed it.
- In non-interactive mode the agent cannot ask questions, so it guesses. Test cases must not depend on repository state.
- A control must be verified: `CODEOWNERS.md` was merged without any error and did nothing until it was renamed to `CODEOWNERS`.
- The agentic workflow compiles and its safety design works, but the agent job fails with HTTP 502 from the Copilot service on a Copilot Free account. Pinning a model gave the same error. The most likely cause, not proven, is a plan limit. The failure is reported cleanly and nothing is written to the repo.

![The 502 from the engine](docs/screenshots/17-engine-502.png)

## Run it locally
```
python -m venv .venv
.venv\Scripts\activate
pip install duckdb pyyaml "mcp<2"
python scripts/validate_configs.py
```

`run_bronze.py` and `run_silver.py` read the YAML files in `configs/`. The evaluation runner needs the Copilot CLI (`npm install -g @github/copilot`, Node 22 or higher) and a clean working tree: `python scripts/run_evals.py`.

## License

MIT
