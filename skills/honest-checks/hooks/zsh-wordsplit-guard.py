#!/usr/bin/env python3
"""Block zsh word-splitting footguns in Bash tool commands.

In zsh (this machine's shell) an unquoted scalar expansion is NOT word-split,
unlike bash/sh. `V="a b c"; for x in $V` runs ONE iteration with "a b c".
Command substitution $(...) IS split, which is why the asymmetry is so easy
to get wrong.
"""
import json
import re
import sys


def strip_heredocs(cmd):
    lines = cmd.split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = re.search(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1", line)
        i += 1
        if m:
            tag = m.group(2)
            while i < len(lines) and lines[i].strip() != tag:
                i += 1
            i += 1
    return "\n".join(out)


def strip_quoted(s):
    s = re.sub(r"'[^']*'", "''", s)
    s = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s)
    return s


ASSIGN = re.compile(
    r"""(?:^|[;&|(\s])([A-Za-z_][A-Za-z0-9_]*)=(?:'([^']*)'|"((?:[^"\\]|\\.)*)")"""
)
BARE = re.compile(r"\$(?:([A-Za-z_][A-Za-z0-9_]*)\b|\{([A-Za-z_][A-Za-z0-9_]*)\})")
FOR_IN = re.compile(
    r"\bfor\s+[A-Za-z_][A-Za-z0-9_]*\s+in\s+"
    r"(\$(?:[A-Za-z_][A-Za-z0-9_]*\b|\{[A-Za-z_][A-Za-z0-9_]*\}))(?=[\s;&|)]|$)"
)
SET_DASH = re.compile(
    r"\bset\s+--\s+(\$(?:[A-Za-z_][A-Za-z0-9_]*\b|\{[A-Za-z_][A-Za-z0-9_]*\}))(?=[\s;&|)]|$)"
)


def check(cmd):
    body = strip_heredocs(cmd)
    multiword = {}
    for m in ASSIGN.finditer(body):
        val = m.group(2) if m.group(2) is not None else m.group(3)
        if val and " " in val.strip():
            multiword[m.group(1)] = val
    scan = strip_quoted(body)
    findings = []

    for m in FOR_IN.finditer(scan):
        findings.append(
            "`for ... in %s` iterates ONCE in zsh (the whole string is one word), "
            "not once per element." % m.group(1)
        )
    for m in SET_DASH.finditer(scan):
        findings.append("`set -- %s` sets ONE positional arg in zsh." % m.group(1))

    if multiword:
        used = set()
        for m in BARE.finditer(scan):
            name = m.group(1) or m.group(2)
            if name in multiword:
                used.add(name)
        for name in sorted(used):
            findings.append(
                "$%s was assigned the multi-word value %r, but is expanded "
                "unquoted. zsh passes it as ONE argument, not several."
                % (name, multiword[name])
            )
    return findings


def main():
    try:
        data = json.load(sys.stdin)
        cmd = (data.get("tool_input") or {}).get("command") or ""
        findings = check(cmd)
    except Exception:
        return 0
    if not findings:
        return 0
    reason = (
        "zsh word-splitting guard: unquoted scalar expansion does not split in zsh.\n\n"
        + "\n".join("- " + f for f in findings)
        + "\n\nRewrite using one of these (all correct in zsh AND bash):\n"
        "  1. array + quoted splat:  items=(a b c); for x in \"${items[@]}\"; do ...\n"
        "  2. literal list:          for x in a b c; do ...\n"
        "  3. command substitution:  for x in $(printf '%s\\n' a b c); do ...\n"
        "  4. args as an array:      args=(-H 'A: 1' -H 'B: 2'); curl \"${args[@]}\" url\n"
        "If you truly want one word, quote it: \"$VAR\". To force a split, use ${=VAR}."
    )
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }
        },
        sys.stdout,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
