---
on:
  workflow_dispatch:
    inputs:
      table:
        description: "Table name, e.g. green_taxi_trips (configs/bronze_<table>.yml must exist)"
        required: true
        type: string
      columns:
        description: "Columns to keep: source name, output name, type"
        required: true
        type: string
      rule:
        description: "At least one quality rule, using output column names"
        required: true
        type: string

permissions:
  contents: read

engine:
  id: copilot
  model: gpt-5.6-luna

concurrency:
  job-discriminator: ${{ github.run_id }}

tools:
  edit:

network: defaults

safe-outputs:
  noop:
  create-pull-request:
    title-prefix: "[silver-drafter] "
    draft: true
---

# silver-drafter

Draft a Silver config for one table and propose it as a pull request.

## Instructions

1. Read `.github/agents/config-generator.agent.md`, `.github/copilot-instructions.md` and `docs/decisions.md`. Follow their rules.
2. Inputs: table `${{ github.event.inputs.table }}`, columns `${{ github.event.inputs.columns }}`, rule `${{ github.event.inputs.rule }}`.
3. Check that a `configs/bronze_*.yml` has a target path equal to the Silver source path `data/bronze/<table>.parquet`. If none does, create nothing and report with noop.
4. Otherwise create only `configs/silver_<table>.yml`, in the same format as the existing Silver configs. Never edit anything else.
5. Open a pull request with a three-line summary: table, columns kept, rule applied.