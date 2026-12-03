---
name: ducklake-week-replay
description: "Use when proving a local score correction with a fresh DuckLake catalog per run, so snapshot 1 is this run's baseline rather than a leftover retry."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: OpenCode
  model: xai/grok-4.7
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
2. Attach a new DuckLake catalog for every invocation. Snapshot 0 is the empty attach. Require snapshot 1 to be this baseline, then commit the correction as snapshot 2. Dropping a table does not reset snapshot IDs.
3. Query both IDs with `AT (VERSION => n)`. Compare every field by game ID. A schema change is an amendment, not a reprice. Report adds, removes, amendments, reprices, unchanged games, and both totals. Leave the total blank if any score is null.
4. Mark a synthetic value in the exported row. Export in game-ID order, read the Parquet back with DuckDB, and record hashes only from a clean worktree. Repeat on a second fresh catalog and compare output hashes, not receipt hashes.

## Gotchas

A catalog file without its data files is not a backup. A reused catalog can make a retry look like the first snapshot. A dirty worktree must not inherit a clean commit SHA. A missing Parquet reader means unverified, never zero.

## Acceptance

- `Week.test_two_fresh_catalogs_reproduce_and_time_travel_holds` reproduces the exports from two fresh catalogs and reads snapshot 1 and snapshot 2 back. The fixture changes exactly one game; 15 stay identical.
- The two `nfl-week-slice` receipts under `agent-lab/receipts/rehearsal/` record DuckDB 2.0.1, DuckLake catalog 1.1, extension `08089b16dc`, and a clean git SHA.

## Commands

From `agent-lab/`, with pinned raw input present (see `docs/nfl-week-rehearsal.md`):

```bash
AGENT_LAB_REHEARSAL=1 .venv/bin/python -m pipelines.nfl_week  # [WRITE] local rehearsal only
.venv/bin/python -m unittest discover -s tests -p test_week.py
```
