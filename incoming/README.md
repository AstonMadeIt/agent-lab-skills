# incoming/

Skill proposals land here: from builders after a lab passes, from Hermes (H7, including Curator-tracked skills it wrote for itself), and from Grok Bot routines that produced a reusable procedure.

A proposal needs `metadata.author`, `metadata.model` and `metadata.created` (R28). `skillctl validate` enforces this.

The owner reviews the PR, then runs:

```bash
python3 bin/skillctl.py promote <name> --approved-by <owner>
```

Bots cannot promote: skillctl refuses when `AGENT_LAB_BOT` is set in the environment, and branch protection refuses their merges anyway.
