---
name: crew-maintenance
description: "Use when running or writing a scheduled maintenance job for Hermes (caretaker/librarian): deterministic check first, LLM only to explain, silent on success, receipt every run, honor the pause flag."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "14"
  rules: "R3, R11, R25, R29"
---

# crew-maintenance

The maintenance contract every Hermes job follows, so the crew stays cheap, quiet and auditable.

## When to use

- Creating or editing any H1–H8 job.
- A Hermes cron job fails, gets noisy, or costs more than expected.

## When not to use

- Production jobs (those belong in Dagster).
- Anything that would write the lake, merge, or change infra.

## Procedure

1. Write the check as a script in `bots/hermes/scripts/` that prints findings only (empty stdout = healthy).
2. Every script calls `_crew.py` to honor `~/.agent-lab/bots.paused` (exit quietly with a paused receipt) and to fail closed if the flag file is unreadable (R11).
3. Every run writes a crew receipt (job, status, findings count, hashes).
4. Schedule script-only checks with `hermes cron create ... --no-agent --script <file>`.
5. Only when a script has findings does an LLM job draft the brief, issue or PR, attaching this skill.
6. Outputs go to `bot/hermes/*` branches, issues, PR comments, `00-inbox/` or Telegram. Never to `main`, the bucket or infra.

## Gotchas

- Hermes scripts must live in `$HERMES_HOME/scripts/`; the install script symlinks them there.
- A job that always says something trains you to ignore it. Silence is the healthy state.
- Pin the model for LLM jobs so a provider change does not silently change behavior.

## Acceptance

- [ ] 5 consecutive clean scheduled runs with receipts before PR mode.
- [ ] A seeded missing receipt produces exactly one finding.

## Commands

```bash
bash bots/hermes/cron/install.sh            # dry run: prints the hermes cron commands
bash bots/hermes/cron/install.sh --apply    # [WRITE] creates the jobs
hermes cron list
just bots-off                               # [WRITE] pause everything
```
