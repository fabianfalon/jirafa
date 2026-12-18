#!/usr/bin/env python3
"""Managed by factory. Blocks dangerous shell commands from agents.

Usage: guard-shell.py claude|cursor   (reads the hook JSON on stdin)
Inside a factory delivery (FACTORY_RUN=1) the agent is unattended, so STRICT rules apply too: it works only in its
worktree with the tools the project already has.
Claude Code (PreToolUse on Bash): exit 2 blocks and stderr goes back to the agent.
Cursor (beforeShellExecution): prints {"permission": "deny", ...}.
"""
import json
import os
import re
import sys

RULES = [
    (r"--no-verify\b|\bgit\s+commit\b[^|;&]*\s-n\b", "Do not skip git hooks. Fix what the hook reports."),
    (r"\bgit\s+push\b[^|;&]*(\s--force(?![-\w])|\s-f\b|\s\+\S)", "Force-push is not allowed. Use --force-with-lease only if the human asks."),
    (r"\bgit\s+push\b[^|;&]*\s(origin\s+)?(main|master)\b", "Direct push to main is not allowed. Open a PR from a feature branch."),
    (r"\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-[a-z]*f", "Destructive git command. Ask the human first."),
    (r"(^|[\s;&|(])export(\s|$)|(^|[\s;&|(])(printenv|env)(\s*$|\s*[|;&])", "Do not print or export environment variables: they may hold secrets."),
    (r"\bgh\s+pr\s+merge\b", "Merging is a human decision."),
]

START = r"(^|[\s;&|(`$])"
STRICT = [
    (START + r"(sudo|apt(-get)?|brew|snap)\s", "Unattended agents do not install system packages."),
    (START + r"(docker(-compose)?|podman|kubectl)\b", "Unattended agents do not use containers: they could reach other projects' services and their credentials."),
    (START + r"(pip3?|uv\s+pip|python3?\s+-m\s+pip)\s+install\b|" + START + r"(npm|pnpm|yarn|bun)\s+(i|install|add|ci)\b",
     "Unattended agents do not install dependencies. Use the project's tools; report what you could not verify."),
    (START + r"(python3?\s+-m\s+venv|virtualenv|uv\s+venv)\b", "Unattended agents do not create environments. Report what you could not verify."),
    (START + r"(mysql|mysqldump|psql|pg_dump|redis-cli|mongosh?)\b", "Unattended agents do not connect to databases or services directly."),
    (r"(^|[\s/'\"=<])\.env(\.local|\.dev|\.development|\.prod|\.production|\.staging)?($|[\s'\";|&)])|\.ssh/|\.aws/|\.netrc|id_(rsa|ed25519|ecdsa)",
     "Do not read credentials."),
    (r"\b(curl|wget)\b[^|;&]*\|\s*(ba|z)?sh\b", "Do not pipe downloads into a shell."),
]


def main() -> int:
    agent = sys.argv[1] if len(sys.argv) > 1 else "claude"
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        data = {}
    command = (data.get("tool_input") or {}).get("command") or data.get("command") or ""
    rules = RULES + (STRICT if os.environ.get("FACTORY_RUN") else [])
    for pattern, reason in rules:
        if re.search(pattern, command):
            message = f"Blocked by factory guard: {reason}"
            if agent == "cursor":
                print(json.dumps({"permission": "deny", "user_message": message, "agent_message": message}))
                return 0
            print(message, file=sys.stderr)
            return 2
    if agent == "cursor":
        print(json.dumps({"permission": "allow"}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
