---
name: csv-to-parquet-ingest
description: "Use when adding or fixing a source adapter: explicit schema, field allowlist and PII masking, attribution columns, write-audit-publish, idempotent reruns with content hashes, and read-back receipts."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "1"
  rules: "R3, R7, R19, R24"
---

# csv-to-parquet-ingest

Bronze is where bad input is caught, not where it is fixed.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- New source, schema change, encoding problem.

## When not to use

- Reshaping data for gold (that is SQL in gold/).

## Procedure

1. Write the source contract (schema, allowlist, PII map, license, attribution, redistribution).
2. Read with explicit types; never infer in production.
3. Stage → check → publish or quarantine with a readable reason.
4. Content-hash outputs; rerun must reproduce the hash.
5. Receipt + read-back.

## Gotchas

- Shapefiles: validate geometry and CRS at ingest.
- FEC contributor names/addresses are PII with legal use limits: hash or drop at ingest.

## Acceptance

- [ ] Same-date rerun hash matches; injected bad file quarantines; no PII column in bronze.

## Commands

```bash
just ingest <source> --date 2026-12-05 --rehearsal
just receipts <source>
```
