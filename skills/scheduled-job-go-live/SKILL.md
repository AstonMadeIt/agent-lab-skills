---
name: scheduled-job-go-live
description: "Use when promoting any scheduled job (or bot job) to LIVE: fail-closed reads, retries and DLQ, outside watchdog deadlines, digest and red/green/resolved mail, then 5 consecutive clean nights."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "4, 5, 14"
  rules: "R1, R11, R14, R15, R17"
---

# scheduled-job-go-live

Smoke runs prove it works; daily receipts prove it keeps working.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Before calling anything LIVE.

## When not to use

- One-off backfills.

## Procedure

1. Schedule under a machine identity.
2. Watchdog deadline per job on separate infrastructure.
3. Green mail only after read-back.
4. Laptop closed (and Mac mini off) for 48h.
5. 5 clean nights, then LIVE on the proof page.

## Gotchas

- A job that never ran sends no failure; only the watchdog notices.
- Cloud IPs get blocked by some public endpoints; design the honest refusal.

## Acceptance

- [ ] 5-night grid all green from receipts.

## Commands

```bash
just proof
just receipts --last 5
```
