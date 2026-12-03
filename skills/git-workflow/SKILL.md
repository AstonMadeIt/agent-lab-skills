---
name: git-workflow
description: "Use for any change to agent-lab, agent-lab-skills or agent-lab-vault: branch naming, small receipted commits, PRs with evidence, and the rule that only the owner merges to main."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "0, 9, 14"
  rules: "R18, R20, R25"
---

# git-workflow

Git is where agent permissions are actually enforced. Prompts remind; branch protection controls.

## When to use

- Starting work that will change files in any of the three repos.
- Opening, reviewing or updating a PR.

## When not to use

- Changing GitHub settings, tokens or branch protection (owner only; propose in an ADR).

## Procedure

1. Branch from an up-to-date `main`: `lab-N/<task>` for builders, `bot/<agent>/<job>-<date>` for bots, `skill/<name>` for skill proposals.
2. Commit small; each commit message says what and why, and names the receipt key when one exists.
3. Run the pre-commit hook (secret scan, skill validation, neutrality lint on publish drafts). Never bypass it with `--no-verify`.
4. Open a PR with the template: summary, rules touched, receipts, how verified, what is NOT done.
5. Request a cross-family review (R26). Bots never approve and never merge.
6. After merge, delete the branch and write the handoff note.

## Gotchas

- `git push --force` to a shared branch destroys another agent's work; it is denied in opencode.json.
- A PR without receipts is a claim, not proof (R20).
- Do not commit `.agents/skills` (it is a symlink to the skills repo).

## Acceptance

- [ ] PR shows CI green, receipts linked, reviewer from another model family.
- [ ] `main` history contains no direct pushes.

## Commands

```bash
git switch main && git pull --ff-only
git switch -c lab-1/fec-adapter
git add -p && git commit
git push -u origin HEAD      # [WRITE] remote
gh pr create --fill          # [WRITE] remote
```
