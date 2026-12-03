---
name: neutral-copy-lint
description: "Use when drafting or reviewing any Ballot Ledger text, chart caption or dataset note: state the D − R sign convention, give both-direction context for errors, avoid loaded words, and run the neutrality lint."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: canonical
  version: 0.1.0
  labs: "6, 7, 8, 12, 14"
  rules: "R21, R24"
---

# neutral-copy-lint

Neutral by construction: the ledgers score systems (forecasters, maps, money), never parties.

## When to use

- Desk drafts, Red Team reviews, dataset release notes, post titles.

## When not to use

- Gridiron recaps (sports voice is fine there).

## Procedure

1. Write from gold only; every number carries as_of and a receipt key.
2. Whenever a margin appears, state the convention: `margin = D − R`.
3. Whenever a polling or forecast error appears, show its history in both directions (e.g. 2020 vs 2026).
4. Use the same template and chart for both parties.
5. Run `python3 tools/neutrality_lint.py <file>` and fix every error.
6. Attribution block at the end (R24).

## Gotchas

- Adjectives do the slanting: 'collapsed', 'crushed', 'stunning'.
- Selection slants too: showing one party's misses only.
- No predictions about who should win; no calls to vote.

## Acceptance

- [ ] Lint passes; Red Team review has no high-severity findings.

## Commands

```bash
python3 tools/neutrality_lint.py publish/drafts/*.md
```
