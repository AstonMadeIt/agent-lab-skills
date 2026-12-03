---
name: versioned-geography
description: "Use when working with districts, precincts or any boundary: SCD2 map versions with enactment metadata, precinct-to-district bridges with weight method, and interpolation flags on every reallocated vote."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "3"
  rules: "R8, R23"
---

# versioned-geography

Seat math is only as right as the map version it names.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Mid-decade maps, court-ordered swaps, precinct splits, counterfactual seat analysis.

## When not to use

- Statewide-only analysis.

## Procedure

1. Load each enacted plan as a map_version with valid_from/valid_to cycles and enacted_by.
2. Build bridge_precinct_district with weight_method (exact/area/population).
3. Flag interpolated votes.
4. Name the map version in every query.

## Gotchas

- TIGER vintages lag mid-decade enactments.
- Area weights mislead in dense precincts; prefer population or exact.

## Acceptance

- [ ] One state's precinct results re-aggregate onto two maps and the seat difference reproduces from receipts.

## Commands

```bash
just model districts --state TX --versions all
```
