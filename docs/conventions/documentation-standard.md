# Documentation Standard

## Purpose

Each team convention lives in its own markdown file. This makes it easy for humans to find and for AI agents to consume without loading unrelated context.

## File structure

```
docs/conventions/
├── backend/
├── database/
├── frontend/
├── security/
├── testing/
└── workflow/
```

One file per convention. Do not group unrelated conventions in the same file.

## Template

Every convention file must follow this structure:

```markdown
# Convention Name

## Convention

One or two sentences describing the rule clearly.

## Why

Why this convention exists. What problem it solves or what mistake it prevents.

## Good example

\```python
# code showing the right approach
\```

## Bad example

\```python
# code showing what NOT to do
\```

## Real-world example

A concrete case from the codebase where this applies.

## Enforcement

Enforced by: `factory check` (warns about convention docs with no `Enforced by:` or `Not enforced` line)

## Related

- Links to related convention files
```

## Rules

- Use the template above — do not skip sections
- Examples must be in Python, Vue, or SQL depending on the area
- Keep examples minimal — no more than 20 lines each
- Bad examples must show a real mistake, not a strawman
- "Why" must be specific — "it's cleaner" is not acceptable

## Creating a new convention doc

Prefer a rule over a doc. Use the `/create-rule` skill: it turns the convention into a linter rule or a test when one can
check it exactly, and writes a minimal doc (convention, why, `Enforced by:`) next to it. Use this full template only
for conventions no rule can check.
