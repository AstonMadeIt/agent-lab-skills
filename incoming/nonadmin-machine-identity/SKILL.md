---
name: nonadmin-machine-identity
description: "Use when automated jobs need to write or tag in a repo: a dedicated non-admin deploy key or machine identity, no admin ruleset bypass, fail-closed identity checks, and secret-safe transport."
license: MIT
compatibility: "opencode, hermes, claude-code, grok-build"
metadata:
  author: darcy
  model: fireworks/accounts/fireworks/models/deepseek-v4p1-flash-1214
  created: 2026-12-25
  status: draft
  version: 0.1.0
  labs: "control-plane"
  rules: "R1, R3, R11, R18, R25"
---

# nonadmin-machine-identity

Give an automated worker its own least-privilege write identity and remove the human owner's
credentials from the worker path. It prevents the failure where an agent runs with the owner's
admin token, inherits the ruleset's admin bypass on `main`, and widens every automation incident
into a full-repo compromise.

## When to use

- A scheduled job or agent must commit, tag or push to a protected branch, or write to a data branch.
- Review flags "the agent shares the owner's bypass / credentials".
- You are wiring a worker to publish a receipt, tag or `live-data` branch.

## When not to use

- The job only reads (use read-only tokens / `permissions: contents: read` in Actions).
- Pure GitHub Actions jobs that can use the short-lived `GITHUB_TOKEN` with narrow `permissions:`
  (use `scheduled-job-go-live` or `bot-onboarding`).
- Credential rotation of a human account (owner-only action).

## Procedure

1. **Pick the narrowest identity.**
   - A repository-scoped SSH **deploy key** with write access (no admin, one repo) for git
     commit/tag/push from one machine. Generate with `ssh-keygen -t ed25519 -N "" -f ~/.ssh/<name>`,
     `chmod 600`, keep it outside every repo, add via the repo's deploy keys API.
   - Or a non-admin machine collaborator / GitHub App for API writes. Never a personal admin token.
2. **Remove the owner/admin bypass from the ruleset.** Export the ruleset, replace `bypass_actors`
   with only the machine identity (`DeployKey` uses `actor_id: null`; `Integration` needs the app id),
   `PUT` it back, and verify `current_user_can_bypass` is `never` for the owner. Note: the
   `DeployKey` bypass applies to every deploy key on that repo, so keep only the worker key.
3. **Guard the worker fail-closed (R11).** Before any write, require both:
   - `HG_OPS_DEPLOY_KEY` (readable file, mode not group/world-readable, resolved path outside the
     repo) or a machine-user token whose login matches `HG_OPS_MACHINE_LOGIN` and whose repo
     permission is `push=true, admin=false`;
   - an explicit expected-login env value. Missing/ambiguous/admin identity exits non-zero and
     writes a failed receipt, never a quiet skip.
4. **Transport only through the identity.** Build `GIT_SSH_COMMAND="ssh -i <key> -o
   IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=~/.ssh/known_hosts"`
   and the SSH remote URL; never rely on the owner's HTTPS credential helper for worker pushes.
   Set explicit git author env (`HG_GIT_AUTHOR_NAME/EMAIL`) instead of inheriting user config.
5. **Make writes verifiable and idempotent.** Tag/push only new refs (never move existing tags),
   then re-read from the remote (peeled tag commit + commit on the target branch). Re-running after
   success must be a no-op.
6. **Keep secrets out of everything.** Never print or receipt a token or webhook URL (redact to
   scheme+host); put env in the launchd plist / CI secret, not in the repo; run the secret scan.

## Gotchas

- An admin `RepositoryRole` bypass makes every agent using the owner's login an admin push path.
  Removing it is part of the identity change, not a separate nice-to-have.
- A deploy key added with `read_only=false` grants write on the repo; it does not grant admin, but
  a ruleset `DeployKey` bypass applies to all deploy keys. Audit the repo's key list.
- `git push` over HTTPS silently uses `osxkeychain`/owner credentials on a Mac; force the deploy
  key remote + `GIT_SSH_COMMAND` or you have not actually changed the identity.
- Local commit dates are client-clock values; if timing matters, also record a server-side proof
  (e.g. a GitHub Actions check run created on tag push).
- The deploy key on disk must be mode 600 and outside the checkout; a world-readable or in-repo
  key must fail the identity check.

## Acceptance

- [ ] `require_machine` / identity check passes with the deploy key and fails when the env var is
      missing, the key mode is loose, the key is inside the repo, or the login is an admin.
- [ ] Ruleset API shows the admin bypass removed and only the machine identity can bypass.
- [ ] A publish rehearsal against a local bare remote commits, tags, pushes and verifies; a second
      run reports `already_published` with no new commit.
- [ ] Secret scan and tests pass; no key material appears in code, logs, receipts or notes.

## Commands

```bash
# [WRITE] create a repo-scoped write deploy key (private key stays in ~/.ssh, mode 600)
ssh-keygen -t ed25519 -N "" -C "<repo>-ops worker" -f "$HOME/.ssh/<repo>_ops"
gh api repos/<owner>/<repo>/keys -f title="<repo>-ops worker" -f key="$(cat "$HOME/.ssh/<repo>_ops.pub")" -F read_only=false

# [WRITE] tighten ruleset bypass_actors to the deploy key only (save the previous JSON first)
gh api repos/<owner>/<repo>/rulesets/<id> > /tmp/ruleset-before.json
# edit /tmp/ruleset-before.json: bypass_actors=[{"actor_type":"DeployKey","actor_id":null,"bypass_mode":"always"}]
gh api -X PUT repos/<owner>/<repo>/rulesets/<id> --input /tmp/ruleset-put.json

# verify (read-only)
gh api repos/<owner>/<repo>/rulesets/<id> --jq '{bypass_actors,current_user_can_bypass}'
HG_OPS_DEPLOY_KEY="$HOME/.ssh/<repo>_ops" HG_OPS_MACHINE_LOGIN="deploy-key:<repo>-ops" python3 ops/identity.py
```
