---
name: bot-onboarding
description: "Use when adding or changing a bot (Hermes profile, Grok Bot teammate, any new agent): narrow token, budget, kill switch, shadow mode, then PR mode after 5 clean nights."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "0, 14"
  rules: "R1, R25, R26, R29"
---

# bot-onboarding

Bots are users with narrow keys. This is the checklist that keeps a helpful bot from becoming an unaccountable one.

## When to use

- Creating a new bot or profile.
- Widening what an existing bot can do.

## When not to use

- Day-to-day job changes inside an already-approved scope (use crew-maintenance).

## Procedure

1. Write an ADR in `agent-lab-vault/30-decisions/` naming the bot, its model family, job, and exact permissions.
2. Create a fine-grained token scoped to the minimum (Hermes: contents + PRs on its own branches; Grok Bot: issues + PR comments only).
3. Confirm branch protection blocks the bot from merging to `main` (try it).
4. Set a usage cap and add the bot to `just bots-off` and `bots/README.md`.
5. Run in shadow mode (vault inbox + chat only) and log findings vs reality.
6. After 5 consecutive clean scheduled runs, switch that job to PR mode; record the date in the ADR.

## Gotchas

- Grok Bot's computer is shared across its teammates and files persist; keep tokens out of shared files.
- Grok Bot's 'Vault' (logins) is not the Obsidian vault.
- Never give a bot production cloud credentials.

## Acceptance

- [ ] The ADR exists; the merge attempt was blocked; `just bots-off` pauses the bot.

## Commands

```bash
just crew-status
just bots-off      # [WRITE]
just bots-on       # [WRITE]
```
