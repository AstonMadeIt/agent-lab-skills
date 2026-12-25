---
name: golden-set-gate
description: "Use when adding golden sets and a prompt regression gate for an agent stack: hash the baseline prompts, write deterministic sweeps, pre-register bars, receipt the eval run and fail CI on regression."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: darcy
  model: fireworks/accounts/fireworks/models/deepseek-v4p1-flash-1214
  created: 2026-12-25
  status: draft
  version: 0.1.0
  labs: "0"
  rules: "R3, R7, R18, R28"
---

# golden-set-gate

Produces a versioned golden-set suite plus a prompt-hash registry and a CI gate that makes prompt
drift or quality regression visible, before any prompt edit or GEPA loop is allowed. It prevents
"the prompt got better" from being an unproven claim and keeps evaluation runnable with zero
provider credentials.

## When to use

- A new agent, prompt, gateway or retrieval stack needs baselines before prompts are changed or GEPA is touched.
- You need CI to fail on a prompt hash change without a version bump, or on a metric dropping below a bar.
- You want evaluation evidence that can be rechecked from a repo-relative receipt.

## When not to use

- Editing or promoting an existing skill: use `skill-authoring` (R28), not this.
- Scoring a model when provider keys are available and you want model-quality comparisons: use `forecast-bakeoff` for probability scoring and treat this skill only as the harness/gate layer.
- Freezing a published forecast or dataset: use `period-freeze`.

## Procedure

1. **Pin today's prompts first.** Create `prompts/manifest.json` mapping each prompt `id` to `version`, `role`, `path` and `sha256` (include existing agent prompts and SOUL/bot prompts). Add `tools/prompt_registry.py verify` so any edit without a version bump and new hash fails loudly.
2. **Write the golden sets before looking at scores.** One JSONL per suite with stable `id`s and a declared contract; for this stack: retrieval (`id`, `query`, `relevant_docs` pointing at real indexed paths), postmortem (`facts`, `required_citations`, `required_phrases`, `forbidden_claims` + `seeded_bad_draft` negative controls), diff review (`diff`, `expected_findings` with rule + evidence substring + at least one clean diff), triage (`text`, expected `signal_type`, `teams`, `is_lead`, `requires_primary_confirmation`, `injection_detected`).
3. **Build deterministic baselines and scorers.** Put template/rule/keyword baselines in one module (`tools/baselines.py`) and scoring in `tools/eval_harness.py`; score clean drafts and seeded bad drafts so the scorer is shown to catch its own negative controls. No provider calls belong in the baseline path.
4. **Pre-register bars in `eval/bars.json`** covering every suite plus `prompts_verified: true`, with the note stating when they were set and that model baselines are not run.
5. **Add two modes:** `check` is read-only and exits non-zero if any metric is below a bar or the prompt registry fails; `run` is `[WRITE]`, writes `eval/results/*.json`, and writes a write-once receipt (`tools/receipt.py`) into a tracked `eval/receipts/` with golden sets, bars and manifest as inputs and the results/report as outputs. Run `receipt.build` with the repo root as cwd so hashed paths are repo-relative and verifiable anywhere.
6. **Gate CI** on tests + prompt registry verify + `eval_harness.py check`; test the gate itself (clean passes, tampered hash fails, below-bar metrics fail, receipt verifies).
7. **Record the baseline run** and report honestly: deterministic baseline scores certify scorers and detectors, not agent quality; list model baselines as not run when keys are absent.

## Gotchas

- A 1.00 deterministic score is expected when fixtures and rule baselines are authored together; never present it as model quality or pre-registered model evidence.
- Prompt files drift silently unless hashed; a changed prompt without a manifest bump must fail tests and the eval gate.
- Keep derived DBs and caches gitignored; commit golden sets, bars, results and receipts only.
- Seed negative controls with exact expected failed checks so a scorer that stops catching a defect fails CI.
- Missing provider credentials are a fail-closed error (`status: error` ledger row, no transport call), never a silent local substitute.
- Do not tune golden rows to chase a baseline after the first run; add a new versioned golden set instead and say why.
- `[WRITE]` just recipes (`eval-run`, `kb-build`, `gateway-call`, `model-spend`) must be labelled; read-only recipes (`eval-check`, `prompts-verify`, `kb-search`) must not be.

## Acceptance

- [x] `python3 tools/prompt_registry.py verify` returns `"ok": true` with every baseline prompt checked (13/13 in agent-lab PR #3).
- [x] `python3 tools/eval_harness.py check` exits 0 and `passed: true` on the committed golden sets (retrieval n=30 hit@5 1.00 MRR 0.9444; postmortem n=6; diff_review n=9; triage n=12).
- [x] `python3 tools/eval_harness.py run` wrote `eval/results/report.json` and `eval/receipts/eval-golden-sets__20261225T192253+0000.json`; `python3 tools/receipt.py verify` reports `verify: ok`.
- [x] CI run 51835884627 passed with prompt verification, repo-only KB build and eval gate steps.
- [ ] Cross-family review of the proposed skill and harness still owed (R26).

## Commands

```bash
python3 tools/prompt_registry.py verify                       # read-only
python3 tools/eval_harness.py check                           # read-only gate, exit 1 on miss
python3 tools/eval_harness.py run                             # [WRITE] eval/results + eval/receipts
python3 tools/receipt.py verify eval/receipts/<file>.json     # read-only re-hash
python3 tools/kb/build_kb.py --no-siblings --db data/kb/kb-ci.duckdb  # [WRITE] repo-only KB
```
