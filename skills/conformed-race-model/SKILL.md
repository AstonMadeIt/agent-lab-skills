---
name: conformed-race-model
description: "Use when joining anything political across sources: one race_key per contest, deterministic crosswalks to every source ID, and quarantine (never silent fuzzy matching) for anything unmatched."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "3"
  rules: "R7, R22"
---

# conformed-race-model

One race, one key, many source IDs.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- New political source; unmatched IDs; specials and runoffs.

## When not to use

- Sports joins (use nflverse game_id).

## Procedure

1. race_key = cycle|election_type|office|state|district|map_version_id.
2. Crosswalk rows record match_method and receipt.
3. Unmatched → quarantine table + daily report.
4. Signals about tickers go through signal-triage, never straight into the crosswalk.

## Gotchas

- Same district number on two maps is two races.
- A candidate can have several FEC IDs.

## Acceptance

- [ ] Every 2026 House race resolves to exactly one race_key; every market resolves or is quarantined with a reason.

## Commands

```bash
just model crosswalk --report-unmatched
```
