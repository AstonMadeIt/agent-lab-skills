---
name: alarm-hygiene
description: "Use when creating or testing alarms and failure paths: missing-data semantics that match cadence, OK actions, explicit async failure destinations, and never leaving an alarm in ALARM after a test."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "5, 11"
  rules: "R12, R14"
---

# alarm-hygiene

An alarm stuck in ALARM hides the next real failure.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- New alarm; forced-failure tests.

## When not to use

- Dashboards without paging.

## Procedure

1. Set missing-data behavior per cadence.
2. Add OK actions so 'resolved' mail arrives.
3. Test where failed async invocations land (scheduler DLQ vs on-failure destination).
4. Return every alarm to OK after tests.

## Gotchas

- Monthly job + 'missing = breach' = permanent ALARM.

## Acceptance

- [ ] After the chaos week every alarm is OK and each fault has a receipt.

## Commands

```bash
just alarms --state
```
