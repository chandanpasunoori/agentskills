# Agent skills

Skills for Claude Code and other agents that read `SKILL.md` folders.

They're strict about permission. Anything that leaves the machine or can't be undone (commit,
push, posting a review, deleting) waits for an explicit request for that
specific action, and one approval never carries over to the next.

| Skill | What it does |
|:--|:--|
| [change-discipline](skills/change-discipline/SKILL.md) | Change only what was asked. No unrequested refactors, comments or file moves; find callers before editing; report exactly where code changed. |
| [git-hygiene](skills/git-hygiene/SKILL.md) | Commit and push only when asked, one-line messages with no AI attribution, rebase instead of merge, code changes in a separate worktree, short PR descriptions. |
| [honest-checks](skills/honest-checks/SKILL.md) | Checks that can actually fail: tell "nothing found" from "command failed", prove a watcher's success branch first, compare failures with main. Covers zsh's no-word-splitting rule, and ships a Claude Code hook that blocks it. |
| [code-search-ladder](skills/code-search-ladder/SKILL.md) | rg, then ast-grep, then the language server: the cheapest tool that answers where code is and who calls it. |
| [review-checklist](skills/review-checklist/SKILL.md) | What to look for in a pull request, in priority order: first whether the change should exist at all. Comments an author can act on; reviews stay pending until you submit them. |
| [contract-first-proto](skills/contract-first-proto/SKILL.md) | Protocol Buffer changes: never edit generated code, ask before touching a `.proto`, keep wire compatibility, reserve removed fields. |
| [zellij](skills/zellij/SKILL.md) | Drive zellij from an agent without stealing your focus: panes, tabs, teammates in their own tabs, reading pane output, typing into REPLs and TUIs. Ships `zj`, a helper script that adds the checks zellij itself skips. |

## Install

With the [skills CLI](https://skills.sh/):

```sh
npx skills add chandanpasunoori/agentskills            # all skills
npx skills add chandanpasunoori/agentskills@zellij     # one skill
```

Or clone the repo and link the skills into `~/.claude/skills`:

```sh
git clone https://github.com/chandanpasunoori/agentskills && cd agentskills && ./link.sh
```

`link.sh` is safe to rerun, and it never replaces an existing skill folder of the same name.
