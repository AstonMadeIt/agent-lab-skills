---
name: t3code-cockpit
description: "Use when running builder or reviewer threads from T3 Code: thread naming, one thread per task note, cross-family review threads, and what to do when a nightly update misbehaves."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "0, 9"
  rules: "R2, R20, R26"
---

# t3code-cockpit

T3 Code is the control surface for the builders (OpenCode, Grok Build). It does not replace their own config; it starts them and shows their events in one place.

## When to use

- Starting a lab task, a review, or a parallel build.
- Steering threads from the phone.

## When not to use

- Bot maintenance (Hermes runs on its own cron; Grok Bot in its own app).

## Procedure

1. One T3 Code project per repo; open the workspace folder on the Mac mini.
2. Name threads `lab-N/<task>` (builder) and `review/lab-N/<task>` (reviewer).
3. Builder thread: OpenCode with the `builder` agent. Review thread: Grok Build, or OpenCode's `reviewer` subagent on a different model (R26).
4. For parallel work, a planning thread can use the T3 Code MCP to create, message and wait on child threads; every child ends in a PR.
5. Use a git worktree for any thread touching shared files.
6. When a thread ends: handoff note, PR link, receipts.

## Gotchas

- Nightly builds change behavior; record the build you tested in `docs/decisions/` and re-check provider support after updates.
- Reach the server over Tailscale only.
- Mac mini memory: at most two builder threads at once while Hermes runs.

## Acceptance

- [ ] Every thread maps to a PR or a handoff note; no orphan threads at week end.

## Commands

```bash
npx t3@latest --help        # or the desktop/nightly app
git worktree add ../agent-lab-wt/lab-3 lab-3/race-model
```
