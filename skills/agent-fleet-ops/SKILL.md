---
name: agent-fleet-ops
description: "Use when running several builder agents at once: one session per task note, worktrees for shared files, per-session logs, handoffs, memory budget on the Mac mini."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "9"
  rules: "R2, R18, R20"
---

# agent-fleet-ops

Many agents, one repo, no collisions.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Parallel labs; long sessions.

## When not to use

- Bot maintenance jobs (crew-maintenance).

## Procedure

1. One task note per session in the vault control plane.
2. Worktree per thread touching shared files.
3. Session log: task, harness, model, duration, cost, outcome, receipts.
4. Handoff and fresh session when context grows.

## Gotchas

- Two agents editing the justfile at once: give each module an owner.

## Acceptance

- [ ] Two agents finish in parallel with zero merge conflicts on owned files.

## Commands

```bash
git worktree list
```
