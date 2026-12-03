---
name: ducklake-week-replay
description: "Use when proving a local score correction and a deterministic retry across DuckLake snapshots."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: OpenCode
  model: openai/gpt-6.2-astra
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: ""
  rules: ""
---

# ducklake-week-replay

Use a retained catalog snapshot to prove exactly which rows changed, even after the current table has moved on.

## When to use

A bounded local rehearsal with pinned source bytes, a stable row key and one synthetic correction.

## When not to use

This does not prove production object lock, distributed writer isolation or scheduled readiness. Use `period-freeze` for published snapshots.

## Procedure

1. Hash the source and fixture separately. Stage only the named week; assert game grain and completeness before the first commit.
2. Use a dedicated DuckLake catalog and data directory. Commit the baseline, then the conditional correction separately. Retain both snapshot IDs.
3. Reopen the catalog; query both IDs with `AT (VERSION => n)`. Compare every projected field by game ID. Report adds, removes, amendments, reprices and unchanged games alongside both totals.
4. Export in game-ID order. Read each Parquet file back with DuckDB, record hashes and row counts, then repeat from the same pinned inputs.

## Gotchas

A DuckDB catalog file without its DuckLake data files is not a backup. Receipt timestamps can differ on retry; compare output hashes, not hashes of receipts. A missing Parquet reader means unverified, never zero.

## Acceptance

- `Week.test_retry_reopens_catalog_and_reproduces_exports` reproduces both exports and the report after reopening the catalog. The fixture changes exactly one game; 15 stay identical.
- Verify both `nfl-week-slice` receipts under `agent-lab/receipts/rehearsal/`.

## Commands

From `agent-lab/`, with pinned raw input present (see `docs/nfl-week-rehearsal.md`):

```bash
AGENT_LAB_REHEARSAL=1 .venv/bin/python -m pipelines.nfl_week  # [WRITE] local rehearsal only
.venv/bin/python -m unittest discover -s tests -p test_week.py
```
