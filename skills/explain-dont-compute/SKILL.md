---
name: explain-dont-compute
description: "Use when an agent explains a number or a movement: cite receipts and model outputs, never compute new numbers in-session, and banner-mark fixture output."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "8"
  rules: "R7, R20"
---

# explain-dont-compute

Explanations reference evidence; they do not create it.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Quant briefs, Desk drafts, morning brief.

## When not to use

- Building gold (that is SQL with a receipt).

## Procedure

1. Pull numbers from gold rows with receipt keys.
2. Explain movement with mix-shift decomposition outputs, not new arithmetic.
3. Mark fixtures with a banner.

## Gotchas

- A number typed into prose has no lineage.

## Acceptance

- [ ] Every number in the brief has a receipt key.

## Commands

```bash
just quant --explain <metric_id>
```
