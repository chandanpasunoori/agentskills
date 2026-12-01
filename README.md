# Agent skills

Skills for Claude Code and other agents that read `SKILL.md` folders.

| Skill | What it does |
|:--|:--|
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
