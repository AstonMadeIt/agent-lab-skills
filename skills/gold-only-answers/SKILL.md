---
name: gold-only-answers
description: "Use when answering any question about lab numbers: answer only from gold in three lines (answer, number with as_of and freshness, source with receipt), label stale or partial data, and say 'not defined' for undefined metrics."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "6"
  rules: "R3, R7, R17, R21"
---

# gold-only-answers

One definition, one SQL, one owner, one number.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- `just ask`, Desk drafts, briefs.

## When not to use

- Exploratory analysis (do it in a notebook; promote to gold before quoting).

## Procedure

1. Look up metric_id in gold/catalog.yaml.
2. Read the gold row; never compute in-session.
3. Three lines: answer → number (as_of, freshness, certification coverage) → source + receipt.
4. Political answers state the sign convention.

## Gotchas

- Partially certified results must say so.

## Acceptance

- [ ] Golden question set passes on values, not just routing.

## Commands

```bash
just ask "Brier score for polls-close Senate forecasts, 2026"
```
