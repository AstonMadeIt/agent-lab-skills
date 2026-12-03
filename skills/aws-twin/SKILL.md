---
name: aws-twin
description: "Use when mapping a lab concept onto AWS-native services for DEA-C01 practice: Glue, Athena, Lake Formation, EventBridge Scheduler, Step Functions, Firehose, CloudWatch, with a tie gate against DuckLake gold."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "11"
  rules: "R1, R2, R3, R12, R16"
---

# aws-twin

Same ledger, native services, provably equal results.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Lab 11; exam practice.

## When not to use

- Production of the main lake.

## Procedure

1. Cost cap and plan review before apply.
2. Rebuild Forecast Ledger ingest → gold.
3. Tie gate vs DuckLake gold at the same as_of.
4. Lake Formation tags hide PII from an analyst role.
5. Force a Step Functions failure and find it where the runbook says.

## Gotchas

- Crawlers infer types you did not choose; compare with an explicit schema.

## Acceptance

- [ ] Tie gate passes on two metrics; spend under cap with a receipt.

## Commands

```bash
tofu -chdir=infra-aws-twin plan
```
