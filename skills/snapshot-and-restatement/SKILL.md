---
name: snapshot-and-restatement
description: "Use when a source overwrites history (results, filings, injuries, market listings): snapshot daily, build SCD2 from snapshots, and report restatements as amended/added/removed/repriced with as-reported and net numbers."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "2"
  rules: "R5, R6, R8, R10"
---

# snapshot-and-restatement

History you do not capture today is gone tomorrow.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Certification season, FEC amendments, injury reports, closed markets.

## When not to use

- Append-only sources with full history.

## Procedure

1. Daily full snapshot with observed_at.
2. SCD2 from consecutive snapshots.
3. Restatement report per run: itemized deltas.
4. Dual numbers where amendments exist.
5. Gap days reported, never interpolated.

## Gotchas

- Unofficial → certified is a restatement, not an error.
- Two clocks: the source's timestamp vs when you observed it.

## Acceptance

- [ ] A past day rebuilds exactly from snapshots; a seeded recount appears as an itemized restatement.

## Commands

```bash
just snapshot <source>
just restatements <source> --since 2026-11-03
```
