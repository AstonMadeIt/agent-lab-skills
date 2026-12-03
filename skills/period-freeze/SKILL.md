---
name: period-freeze
description: "Use when publishing anything that must never change after a cutoff (playoff forecasts, monthly FEC totals, certified results): explicit period, cutoff guard, conditional create, object lock, tie gate, catch-up and restatement re-runs."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "3, 4"
  rules: "R2, R3, R4, R6, R13, R16"
---

# period-freeze

The close pattern, generalized.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Any freeze or 'as of' publication.

## When not to use

- Exploratory snapshots.

## Procedure

1. Resolve the period at run time in a named timezone; assert the cutoff passed.
2. Conditional create so overlapping runs freeze once.
3. Object-lock the frozen object.
4. Tie to an official total; quarantine on mismatch after one delayed retry.
5. Re-run at +1 and +5 days and itemize changes.

## Gotchas

- Playoff rounds start on different days: cutoff comes from the schedule, not a weekday.
- Kill between rows and receipt must leave a detectable orphan.

## Acceptance

- [ ] Exactly one freeze per period across overlapping attempts; pre-cutoff run refuses.

## Commands

```bash
just freeze nfl --round wildcard
just freeze fec --period previous
```
