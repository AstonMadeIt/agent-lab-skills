---
name: publish-from-gold
description: "Use when building a public dataset release or post: everything from gold, attribution per source, forbidden sources refused, neutrality lint passed, owner publishes."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: agent-lab-sdk
  model: seed
  created: 2026-12-02
  status: draft
  version: 0.1.0
  labs: "12"
  rules: "R3, R17, R21, R24"
---

# publish-from-gold

Public outputs are receipts you can share.

> **Draft.** Seeded from the plan. The lab that owns this skill replaces it with what actually worked, through `incoming/` and `skillctl promote`.

## When to use

- Dataset releases, blog posts, consulting proof packs.

## When not to use

- Internal notes.

## Procedure

1. Build the release from gold with receipt keys.
2. Generate the data dictionary from catalog.yaml.
3. Attach attribution; refuse any `forbidden` source.
4. Run neutrality lint; request Red Team review.
5. Owner publishes.

## Gotchas

- Agents never post or publish anywhere external.

## Acceptance

- [ ] Release builds with zero manual numbers; forbidden source fails the build.

## Commands

```bash
just publish-candidate <release>   # [WRITE] bucket only
```
