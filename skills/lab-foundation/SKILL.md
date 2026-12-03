---
name: lab-foundation
description: "Use when setting up or repairing the lab's foundation: budget alarm, bucket with versioning and object lock at creation, machine roles, kill switch, catalog backups you have restored, and an honest just surface."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "0"
  rules: "R1, R11, R16, R18"
---

# lab-foundation

Everything later depends on this being boring and verified.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Lab 0, or any rebuild of infra.

## When not to use

- Day-to-day pipeline changes.

## Procedure

1. Budget alarm and MFA first.
2. OpenTofu plan reviewed by the owner before apply.
3. Bucket created with versioning + object lock (cannot be added cleanly later).
4. Per-job roles; `just whoami` proves the machine identity.
5. Kill switch: one flag, read fail-closed.
6. Nightly `pg_dump` of the DuckLake catalog, and a restore you actually ran.

## Gotchas

- A backup you have not restored is a hope.
- `|| true` hides failures; banned in the justfile.

## Acceptance

- [ ] Lock-test object refuses deletion; restore receipt exists; `just off` makes a job refuse with 'paused'.

## Commands

```bash
just whoami
tofu plan     # review
tofu apply    # [WRITE] owner approval required
```
