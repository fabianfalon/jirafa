# Conventional Commits

Reference: https://www.conventionalcommits.org/

## Convention

All commits follow the Conventional Commits format. This enables automatic changelog generation, clear history, and consistent communication across the team.

## Format

```
<type>(<scope>): <short description>

<body — optional>

<footer — optional>
```

### Type

| Type | When to use |
|---|---|
| `feat` | A new feature visible to the user |
| `fix` | A bug fix |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Performance improvement |
| `test` | Adding or updating tests |
| `docs` | Documentation only |
| `chore` | Build process, dependencies, tooling |
| `ci` | CI/CD configuration |
| `style` | Formatting, missing semicolons — no logic change |

### Scope

Optional. The area of the codebase affected. Use the app or module name.

```
feat(accounts): add email verification flow
fix(billing): correct prorate calculation on downgrade
chore(deps): bump fastapi to 0.116.1
```

### Short description

- Lowercase, no period at the end
- Imperative mood: "add", "fix", "update" — not "added", "fixed", "updated"
- Max 72 characters

### Body

Explain the **why**, not the what. The diff already shows what changed.

```
fix(auth): prevent token reuse after logout

JWT tokens were being accepted after logout because we only
deleted them client-side. Added a server-side blacklist checked
on every request.
```

### Breaking changes

Add `BREAKING CHANGE:` in the footer with a description:

```
feat(api): change pagination response shape

BREAKING CHANGE: list endpoints now return { count, next, previous, results }
instead of a plain array. Clients must update their response handling.
```

---

## Good examples

```
feat(accounts): add deactivate endpoint
fix(orders): return 404 when order belongs to another user
refactor(billing): extract invoice calculation to service layer
test(accounts): add factory for UserProfile model
chore(deps): pin all requirements to exact versions
docs(api): add pagination examples to API design doc
ci: add pip-audit to security checks
```

## Bad examples

```
fix stuff                          # no type, no description
WIP                                # not descriptive
Fixed the bug                      # past tense, no type, no scope
feat: Added new feature for users  # past tense, uppercase
FEAT(USERS): ADD ENDPOINT          # all caps
```

---

## Enforcement

The `commit-msg` hook in `.githooks/` validates the format before the commit is created and rejects
any AI attribution trailer. `factory init` enables it with `git config core.hooksPath .githooks`.

Enforced by: `.githooks/commit-msg`

---

## No AI attribution

Commits are authored by the person who directs the work. Never add `Co-Authored-By` trailers or
"Generated with" lines that name an AI tool or model. If you need to know which model did what,
that belongs in local telemetry or the PR, never in git history.

Enforced by: `.githooks/commit-msg` and `attribution: false` in `.claude/settings.json`

---

## Branches

- Never commit directly to `main`, `master`, `develop` or `dev` — always work on a feature branch
- Branch names follow `<type>/<short-slug>` — e.g. `feat/email-verification`, `fix/order-ownership`
- Never force push to `main` or `master`

## Pull requests

- PR title follows the same format as a commit subject: `type(scope): summary`
- PR title and body must be written entirely in English
- PR body must include: what changed, why it changed, and any relevant notes for the reviewer

---

## Using the AI agent

Ask the agent to commit (or run `/commit`). The `commit` skill reviews the changes, proposes the
message, waits for your confirmation and commits. It never pushes unless you ask.
