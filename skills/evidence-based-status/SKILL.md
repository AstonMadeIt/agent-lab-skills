---
name: evidence-based-status
description: "Use when building or reading the proof page: status comes from outputs, receipts and alarm states, never from configuration; every benchmark point cites a receipt."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "10"
  rules: "R17, R18"
---

# evidence-based-status

Status reports evidence, not configuration.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Proof page work; 'is it LIVE?' questions.

## When not to use

- Planning documents.

## Procedure

1. Per component: latest output + last-modified, latest receipt body, alarm state, schedule state.
2. 5-night grid rendered from receipts.
3. No hardcoded numbers.

## Gotchas

- An enabled schedule is not a running job.

## Acceptance

- [ ] Breaking one job turns its row red from evidence alone.

## Commands

```bash
just proof
```
