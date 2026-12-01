---
name: honest-checks
description: Make verification honest. Every check must be able to fail and must tell "found nothing" apart from "the command failed"; prove a watcher's success branch fires before arming it; compare test failures with the base branch before calling them pre-existing; treat rough linters as hints, not gates. Includes zsh's no-word-splitting rule, a common cause of checks that silently never match, and a Claude Code hook that blocks it. Use when writing a verification step, a polling or watch loop, a background wait, a test report, or shell commands under zsh.
---

# Honest checks

A check that cannot fail is not a check. "Silence" and "done" must never be the same value.
Before arming any check, ask: if this broke right now, would it say so?

## Rules

1. **Tell nothing from failure.** `grep -c` prints `0` and exits 1 when nothing matches, so
   `n=$(cmd | grep -c x)` reads the same whether `cmd` found nothing or crashed. Capture the
   exit status of the command you care about (`${PIPESTATUS[0]}` in bash, `${pipestatus[1]}` in
   zsh). Never send stderr to `/dev/null` and then treat empty output as success.
2. **Prove the success branch before arming a watcher.** Run the check once against the current
   state. If the condition is already true, it must print its done line. A watcher whose success
   branch can't be reached runs to its timeout long after the thing finished.
3. **Three distinct outcomes.** A poll loop prints done, failed and timed out differently. Every
   network call gets a timeout, and independent targets are checked independently, so one dead
   endpoint can't stall the rest.
4. **Done means running, not submitted.** For a rollout, compare what's live with what you
   shipped. In Kubernetes, the image tag matches, `updatedReplicas == replicas ==
   availableReplicas`, and `observedGeneration >= generation`.
5. **Compare failures with the base branch** before calling them pre-existing: run the failing
   test there. Keep a list of known failures on main and update it when main changes. Report
   only new failures as yours.
6. **A rough tool is a hint, not a gate.** A linter that disagrees with the real compiler in both
   directions proves nothing either way. Use it to compare its messages against main, and
   name the real gate: the actual compiler, a dry-run deploy, a test environment. Never report
   "lint clean" as evidence that it works.
7. **"Not found" only counts if the search could have found it.** If a known positive would have
   been missed, for example callers that use an IP literal while you search by name, the empty
   result proves nothing.
8. **Skipped tests prove nothing.** Tests that skip silently without a database or config look
   green. Check they actually ran (verbose output, a count of passes), start the dependency, or
   report them as skipped.
9. **A new test must fail without the fix.** Revert the fix, run the test, see it fail, restore.
10. **Report failures as failures,** with their output. A step you skipped is reported as skipped.

## zsh does not word-split

In zsh an unquoted scalar expansion is **one word**, unlike bash and sh. Command substitution
`$(...)` *is* split, and that asymmetry is what makes this easy to get wrong.

| form | zsh result |
| :-- | :-- |
| `V="a b c"; for x in $V` | **1** iteration, `x="a b c"` |
| `V="a b c"; cmd $V` | **1** argument |
| `for x in $(printf '%s\n' a b c)` | 3 iterations |
| `A=(a b c); for x in "${A[@]}"` | 3 iterations |
| `for x in a b c` | 3 iterations |
| `${=V}` | 3 words (zsh's explicit split operator) |

**Never build a list or a set of arguments in a scalar and expand it unquoted.** Use an array
with a quoted splat (`"${arr[@]}"`), a literal list, or `$(...)`. To pass flags, build an array:
`args=(-H 'A: 1' -H 'B: 2'); curl "${args[@]}" url`. Write background watchers in Python, or in
bash with arrays. `set -- $out` under zsh sets one argument, and the fields never separate.

### The guard hook

[`hooks/zsh-wordsplit-guard.py`](hooks/zsh-wordsplit-guard.py) is a Claude Code `PreToolUse`
hook. It blocks the two forms that are always bugs in a Bash tool command: `for … in $scalar`
or `set -- $scalar`, and a multi-word scalar expanded unquoted. It ignores heredoc bodies and
quoted spans, so a Python heredoc passes. It only sees the command line, not script files the
command runs.

Installing it changes the user's settings, so ask first. To install, copy it to
`~/.claude/hooks/`, make it executable, and add it to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "~/.claude/hooks/zsh-wordsplit-guard.py", "timeout": 10 }
        ]
      }
    ]
  }
}
```
