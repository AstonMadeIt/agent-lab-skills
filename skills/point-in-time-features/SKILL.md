---
name: point-in-time-features
description: "Use when building ML features or scoring forecasts: as-of joins using publish time, censored-history flags, and leakage tests that fail the build."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "6, 7"
  rules: "R8, R10"
---

# point-in-time-features

Features only use what was knowable at prediction time.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Any model training or forecast scoring.

## When not to use

- Descriptive reporting.

## Procedure

1. Join on published_at/released_at, not event time.
2. Mark history beyond retention as censored.
3. Add a leakage test per feature family.

## Gotchas

- Injury reports at publish time, polls at release time, not fieldwork end.

## Acceptance

- [ ] Leakage tests fail on a seeded future-dated feature.

## Commands

```bash
just ml features --check-leakage
```
