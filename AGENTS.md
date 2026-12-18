# AGENTS.md

> Operating manual for AI agents on this project (Claude Code reads it through `CLAUDE.md`, Cursor reads it directly).
> Blocks between `factory:` markers are rewritten by `factory sync`. Edit only under "Project notes".

<!-- factory:core:start -->
## Factory principles

This project uses the factory kit. These rules apply to every agent (Claude Code, Cursor) and every task.

### 0. Verify, do not guess

- Your output is trusted only when verified: run the code, the tests or the app the way a user would.
- Never state a root cause without evidence from code you read and behavior you observed.
- If you cannot verify something, say so explicitly and say what is missing. Never hand verification back to the human silently.
- In reports, keep observed facts, hypotheses and confirmed causes separate.

### 1. Before the first write

- Read only the convention docs that the task touches (see "Conventions" below). Do not read all of them upfront.
- Bugs: reproduce first. Write a failing test that shows the bug before touching the code.
- Features: define how you will check the result before writing code. Larger tasks start with `/create-plan`.
- Use `git log` and `git blame` on the affected files as primary context.
- To create something new, copy the closest existing example in the codebase instead of inventing a structure.

### 2. Done means

All of these are true:

- The project check command passes (see "Project commands").
- New or changed tests fail without the change and pass with it. A test that passes on the old code proves nothing.
- The behavior was observed (test output, command output, request and response), or the reason it could not be observed is stated.
- No check was disabled, skipped or weakened.

### 3. Failure budget

After 3 failed attempts at the same problem, stop. Report what you tried, what you observed and your best hypothesis, and ask. More attempts without new evidence only burn tokens.

### 4. Rules beat prose

Strongest to weakest: code and API design, types, linters and tests, hooks and CI, this file, skills, human review.

- Never disable, skip or weaken a check to make it pass: no `# noqa`, `# type: ignore`, `eslint-disable`, `any` or `--no-verify` unless the human approves it in this session.
- When the human corrects you on a convention, fix the change and then run `/create-rule`: a convention a rule can check becomes a rule; only the rest becomes a short doc.
- Comments explain the why, never the what, and never narrate history or the conversation. Context goes in the commit body and the PR.

### 5. Git

- Work on a feature branch (`<type>/<short-slug>`). Never commit to, rebase or push the main or integration branch directly.
- Conventional Commits, one logical change per commit, imperative mood. Use the `/commit` skill.
- **No AI attribution**: never add `Co-Authored-By` trailers or "Generated with" lines naming an AI tool or model, in commits or PRs. The `commit-msg` hook rejects them.
- Never force-push, never use `--no-verify`. Push and open PRs only when the human asks. Merging into the main branch is always a human decision.

### 6. Language

- Code, comments, docstrings, tests, commits, PRs and plans are written in English.
- User-facing strings may be in the product's language. When editing an existing file, keep its language.

### 7. Safety

- Never trust user input: validate at the boundary. No raw SQL without parameters. Always check resource ownership.
- No secrets in code, logs or commits. Never print or `export` environment variables with secrets.
- Never install Python packages outside a virtual environment. Ask which tool and environment to use if there is none.
- Never use production data or accounts.
<!-- factory:core:end -->

<!-- factory:stack:start -->
## Stack rules

### Python

- Python 3.12+. Lint and format with ruff; follow the repository's ruff configuration.
- Explicit return types on all functions. No `print()` in production code: use the logger.
- Tests with pytest: read `docs/conventions/testing/pytest-conventions.md` before writing tests.
  Test behavior, not implementation. Factories (factory_boy) over hardcoded fixtures. No mocks outside test files.
- New behavior is driven by tests: see `docs/conventions/testing/tdd-process.md` and the `/tdd` skill.
<!-- factory:stack:end -->

<!-- factory:commands:start -->
## Project commands

Run from the project root. Empty means not available: never invent one.

- Main branch: `main`
- Integration branch: `dev`
- setup: (not set)
- dev: (not set)
- check: `.venv/bin/python -m ruff check . && .venv/bin/python -m mypy && .venv/bin/python -m pytest -q`
- format: (not set)
- lint: `.venv/bin/python -m ruff check .`
- typecheck: `.venv/bin/python -m mypy`
- arch_check: (not set)
- test: `.venv/bin/python -m pytest -q`
- e2e: (not set)
<!-- factory:commands:end -->

<!-- factory:conventions:start -->
## Conventions

Convention docs live in `docs/conventions/`. Read only the ones the task touches, when it touches them:

- `docs/conventions/documentation-standard.md`
- `docs/conventions/workflow/conventional-commits.md`
- `docs/conventions/security/owasp-top10.md`
- `docs/conventions/testing/pytest-conventions.md`
- `docs/conventions/testing/tdd-process.md`

Project-specific conventions are listed under Project notes.
<!-- factory:conventions:end -->

## Project notes

Owned by you. The factory never touches anything below this line.

- Stack and versions:
- Repo layout:
- How to run the app locally:
- Domain glossary:
- Project-specific conventions (and the rule that enforces each):
- Known pitfalls:
