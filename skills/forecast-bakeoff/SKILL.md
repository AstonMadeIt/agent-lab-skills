---
name: forecast-bakeoff
description: "Use when evaluating any forecaster (NFL model, closing line, pollster, rating shop, market): pre-registered bars, shared scorer (Brier, log loss, calibration, directional accuracy), pinned model bundle, honest small-sample reporting."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "7"
  rules: "R7, R9, R16, R20, R21"
---

# forecast-bakeoff

A forecast is a forecast: one scorer for sports and elections.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Scoring frozen forecasts after resolution; champion/challenger.

## When not to use

- Explaining why a forecast moved (use explain-dont-compute).

## Procedure

1. Commit bars before evaluation; changing a bar later is a restatement.
2. Score only forecasts frozen before the event.
3. Report n next to every score.
4. Pin model + calibrator + feature map as one bundle.
5. Show errors in both directions for political forecasters.

## Gotchas

- Playoffs are ~a dozen games; report season-long results next to playoff-only.

## Acceptance

- [ ] Mismatched calibrator fails the bundle check; scoreboard reproduces from receipts.

## Commands

```bash
just ml score --set nfl-playoffs-2026
just ml score --set midterms-2026 --horizons 90,30,7,1,close
```
