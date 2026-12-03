---
name: independent-audit
description: "Use when a lab, PR or bot claims something is done or LIVE: audit the claim read-only against receipts and evidence, from a different model family than the author."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "8, 9, 14"
  rules: "R17, R20, R26"
---

# independent-audit

Agents prove; agents do not assure. This is the read-only audit that turns claims into evidence or into findings.

## When to use

- Before marking any lab acceptance as passed.
- Reviewing a bot PR or a publish PR.

## When not to use

- Fixing the problems you find (report them; the author fixes).

## Procedure

1. List every claim in the PR or handoff ("tests pass", "5 clean nights", "ties to official total").
2. For each claim, find the evidence: receipt key, CI run, query output, file hash.
3. Mark each claim PROVEN, UNPROVEN or FALSE, with the evidence path.
4. Check the rules the work touches (from the PR template).
5. Post findings by severity. Never approve your own family's work alone.

## Gotchas

- 'It ran' is not 'it worked'; read the output back (R3).
- Status pages that read config instead of evidence overclaim (R17).

## Acceptance

- [ ] Every claim has a verdict and an evidence path.

## Commands

```bash
gh pr view <n> --json body,commits
python3 tools/receipt.py verify <receipt.json>
```
