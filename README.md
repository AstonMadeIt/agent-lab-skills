# agent-lab-skills

The canonical skills for Agent Lab. One repo, many consumers: OpenCode, Hermes Agent, Claude-compatible harnesses, Grok Build. Every consumer gets a **symlink**, never a copy.

```
skills/        canonical skills (owner-promoted only)
incoming/      proposals from builders and bots (R28)
archive/       old versions, kept by `skillctl promote --replace`
templates/     SKILL.template.md
bin/skillctl.py  the skill manager (Python stdlib only)
skills.lock.json sha256 per canonical skill
targets.json   where skills get linked, and who may promote
```

## Skill format

Each skill is a folder with a `SKILL.md`. Frontmatter follows the open Agent Skills shape that OpenCode, Hermes and Claude-compatible tools read: `name` (matches the folder, lowercase, single hyphens, 1–64 chars) and `description` (1–1024 chars, says *when* to use it). Values containing `: ` must be double-quoted, because real YAML parsers reject them otherwise; `skillctl validate` catches this.

Required sections: **When to use, When not to use, Procedure, Gotchas, Acceptance, Commands.**

Seed skills marked `status: draft` came from the plan. The lab that owns each one replaces it with what actually worked.

## skillctl

```bash
python3 bin/skillctl.py list
python3 bin/skillctl.py validate                 # all canonical + incoming
python3 bin/skillctl.py new my-skill --description "Use when ..." --model <provider/model>
python3 bin/skillctl.py promote my-skill --approved-by owner   # [WRITE] owner only; refuses when AGENT_LAB_BOT is set
python3 bin/skillctl.py manifest                 # [WRITE] skills.lock.json
python3 bin/skillctl.py drift                    # lock + link targets; exit 1 on drift
python3 bin/skillctl.py link --dry-run           # show what would be linked
python3 bin/skillctl.py link                     # [WRITE] link enabled targets
python3 bin/skillctl.py link --target hermes     # [WRITE] link one target even if disabled
```

Edit `targets.json` first: set `owners` to your handle, and enable the targets you use. Keep only one location per harness enabled, since duplicate skill names across locations break discovery.

## Rules this repo enforces

- **R28 skill provenance:** bots and builders write to `incoming/` with author, model and created date. Only an owner promotes.
- **R18 commands tell the truth:** skillctl prints `[WRITE]` for every write and never deletes a real directory.
- `pre-commit` runs `skillctl validate`; CI runs `validate`, `drift` (lock only) and the tests.
