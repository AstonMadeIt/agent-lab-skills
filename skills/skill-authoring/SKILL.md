---
name: skill-authoring
description: "Use when you learned something reusable and want to turn it into a skill: scaffold with skillctl into incoming/, fill the six sections, validate, and open a PR for the owner to promote."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "13, 14"
  rules: "R28"
---

# skill-authoring

Every agent can propose skills; only the owner promotes them. This keeps self-improving agents from silently rewriting shared procedure.

## When to use

- After a lab passes acceptance.
- When a bot (Hermes Curator, Grok Bot) produced a procedure worth keeping.
- When an existing skill was wrong and you know the fix.

## When not to use

- Editing files under `skills/` directly. That is drift; propose a new version in `incoming/` instead.

## Procedure

1. `python3 bin/skillctl.py new <name> --description "..." --model <model>` (writes `incoming/<name>/`).
2. Fill: When to use, When not to use, Procedure, Gotchas, Acceptance, Commands. Keep SKILL.md under 500 lines; put detail in `references/`.
3. `python3 bin/skillctl.py validate <name>` until clean.
4. Open a PR on `skill/<name>` with the acceptance evidence.
5. Owner runs `skillctl promote <name> --approved-by <owner>`, which archives any old version and regenerates the lock.

## Gotchas

- Names must match `^[a-z0-9]+(-[a-z0-9]+)*$` and the folder name.
- Descriptions decide whether an agent loads a skill: say when, not just what.
- Duplicate names across skill locations break discovery.

## Acceptance

- [ ] `skillctl validate` passes; `skillctl drift` passes after promotion.

## Commands

```bash
python3 bin/skillctl.py new my-skill --description "Use when ..." --model opencode/<model>
python3 bin/skillctl.py validate my-skill
python3 bin/skillctl.py promote my-skill --approved-by owner   # [WRITE] owner only
```
