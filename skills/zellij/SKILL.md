---
name: zellij
description: Drive zellij from Claude Code without stealing the user's focus. Run commands in visible panes, give teammates (separate Claude Code sessions) their own tabs, read pane output, type into interactive programs (REPLs, TUIs, login prompts, other Claude Code sessions), and manage detached sessions. Use when running inside zellij ($ZELLIJ is set) and the work involves a pane, tab, split or session; when the user asks to open or run something in a pane or tab, start a dev server or watcher they can see, spawn a teammate, see agents in tabs, check what's in another pane or what another Claude is doing, drive something interactive that the Bash tool can't, or list, create or kill zellij sessions. Plain requests for agents or subagents use the built-in Agent tool, not this skill.
---

# zellij

Zellij is a shared screen. The human is looking at one of its tabs, and that tab may belong to a
different Claude. Everything here is about doing work in zellij **without moving their view** and
**without touching what isn't yours**.

`zj` (next to this file, `~/.claude/skills/zellij/zj`) wraps the JSON plumbing and the checks that
zellij itself doesn't do. Raw commands, JSON fields, KDL layouts and streaming are in
[reference.md](reference.md).

## Use the Bash tool unless zellij adds something

Reach for zellij only when one of these holds:

- the user should watch it live: a dev server, watcher, log tail, or long build or test run
- it needs a real terminal: a REPL, TUI, interactive login, ssh with prompts, a debugger
- it's a teammate or agent: another Claude Code session working in parallel
- it should outlive this Claude session

Running a command just to get its output is the Bash tool's job, not a pane's.

## Where things go

| What | Where |
|:--|:--|
| Teammate (another `claude` session), or an agent the user asked to see in a tab | **its own tab**, named for its role |
| Long-lived process: dev server, watcher, log tail | its own named tab |
| Quick one-off: a test run, a build, a REPL check, a look at something | a pane in **your own** tab, closed when done |

Never put a teammate in a pane, and never split another agent's tab or the user's tab. Plain
"agents" or "subagents" mean the built-in Agent tool, not zellij, unless the user asks for tabs
or wants to watch them.

## Rules

1. **Never move the human's focus.** In zellij, "current", "focused" or "active" tab means the one
   the user is viewing, not yours. Always pass `--no-focus` and target explicitly with `--tab-id`
   or `-p <pane>`. Don't run view-changing actions unless asked: `go-to-tab*`, `focus-*`,
   `move-focus*`, `switch-mode`, `toggle-fullscreen`, `toggle-floating-panes`, `switch-session`,
   `detach`, theme toggles.
2. **Don't create tabs from a layout in a session someone is attached to.** `new-tab --layout-string`
   with `--no-focus` still moved the user's view into the new tab (0.46). Build tabs as
   `zj tab NAME -- cmd` (a plain `new-tab --no-focus`, which held focus in testing), then add panes
   with `zellij run --tab-id T --no-focus`. `zj tab` compares focus before and after and warns. If
   focus moved, put the user back with `zellij action go-to-tab-by-id <their tab>` and tell them.
3. **Floating panes pop over the user's screen.** Only use them when the user asks to be shown
   something.
4. **Own what you make.** Note every pane id, tab id and session name you create. Close only
   those, close them when you're done unless the user wants them kept, and say what's still open
   when you finish. Never close, kill or delete anything you didn't create unless asked. Never
   `kill-all-sessions` or `delete-all-sessions`.
5. **Typing into a pane is typing as the user.** Write only into panes you created, unless the user
   asks otherwise. Never answer another agent's permission prompt or dialog. Read it and tell the
   user instead.
6. **Zellij fails silently on missing panes.** `close-pane`, `dump-screen` and `write-chars` against
   a pane id that doesn't exist exit 0 and do nothing, so an empty read doesn't prove empty output.
   `zj` checks that the pane exists first and exits 3 if it doesn't.
7. **Never run interactive zellij commands from Bash.** Bare `zellij`, `zellij attach` without `-b`,
   and `zellij watch` take over the terminal and hang. `zellij prompt` pops UI onto the user's
   screen, so use AskUserQuestion instead.

## zj

```
zj [-s SESSION] COMMAND
  self                          this pane, its tab id and the session
  find NAME                     pane id of the one pane titled NAME
  state ID                      summary: exited/exit, shell phase, claude state, tab, cwd
  read ID [--full] [-n N]       pane text (viewport, or scrollback with --full), blank tail trimmed
  wait ID [--timeout S]         until command exited / agent not Working / shell at prompt (300s)
  sh ID 'cmd' [--timeout S]     run cmd in a live shell pane, wait, print exit=N (300s)
  ask ID 'msg' [--timeout S]    send msg to an idle Claude Code pane, wait for its turn (900s)
  tab NAME [--cwd D] [-- CMD]   background tab; prints tab=ID pane=terminal_N; warns if focus moved
  clients                       CLIENT_ID PANE_ID per attached client (focus snapshot)
exit: 0 ok · 1 usage/not found · 2 zellij/jq failed · 3 pane gone · 124 timeout
```

A program's own exit status is **printed** (`exit=N`), never returned, so it can't be mistaken for
a `zj` failure. Pane ids are `terminal_N`; a bare `N` means `terminal_N`. Pull fields out of
`zj tab` output with `sed`, not zsh nested expansion: `p=$(printf '%s' "$r" | sed -n
's/.*pane=\([^ ]*\).*/\1/p')`.

## Recipes

### Quick command in a pane, with a notification when it ends

Start it from the Bash tool with `run_in_background: true`:

```bash
zellij run --no-focus --block-until-exit -n tests-auth -- bun run test src/auth
```

The background notification carries the command's exit code, and the pane stays open (held) so
the user can scroll it. Then run `zj read "$(zj find tests-auth)" -n 80`, and close it with
`zellij action close-pane -p <id>`.

- A blocking `run` prints no pane id, so give each pane a unique name and use `zj find`. A
  non-blocking run prints the id: `id=$(zellij run --no-focus -n build -- make)`, then `zj wait "$id"`.
- `--block-until-exit-success` and `--block-until-exit-failure` hang on the other outcome, because
  the held pane waits for someone to press Enter. Use `--block-until-exit` and check the code, or
  wrap the command in `timeout`.
- `zellij run --no-focus` without `--tab-id` lands in your own tab. Add `-d right` or `-d down` to
  choose the split, and `--close-on-exit` when nobody needs the output.
- For complete output, have the command `tee` to a file in the scratchpad and Read that file.
  `dump-screen` returns the visible grid (`--full` adds scrollback), wrapped and padded.

### Long-lived process in its own tab

```bash
zj tab dev-server --cwd "$PWD" -- bun run dev      # → tab=4 pane=terminal_20
zj read terminal_20 -n 20                          # did it come up?
```

When the command exits, its pane stays held: `zj state` shows `exited` and `exit_status`, and the
user can press Enter in it to rerun.

### Teammate or agent in its own tab

```bash
out=/abs/path/to/your/scratchpad/reviewer.md      # the session scratchpad from your system prompt
r=$(zj tab reviewer --cwd "$PWD" -- claude -n reviewer \
  "Review the diff on this branch. Write findings to $out, then stop.")
p=$(printf '%s' "$r" | sed -n 's/.*pane=\([^ ]*\).*/\1/p')
zj wait "$p" --timeout 1800          # → claude=Done attention=Done
# Read $out
zj ask "$p" "Now check the tests too; append to $out." --timeout 900
```

- Claude Code reports its state to zellij (`program_status`, app `claude-code`): nothing while it
  starts, `Working` during a turn, `Done` when the turn ends. `zj wait` returns once the agent
  isn't `Working`. `zj ask` refuses to send while the agent is working, sends with bracketed paste
  plus Enter (safe for multi-line text), and waits for a fresh state change.
- Pass the first task as the CLI argument. An agent started without a prompt reports no state, so
  `zj wait` on it runs to the timeout.
- Have the agent write its result to a file and read the file. Scraping the TUI loses text. Use
  `zj read "$p" --full` only for a quick look.
- If `wait` or `ask` returns with an attention value other than `Done`, the agent is probably
  blocked on a permission prompt or question. `zj read` it and tell the user (rule 5).
- To run agents in parallel, launch them all, then `zj wait` each one in its own background Bash
  call, so you're notified as each finishes.
- `zellij action close-tab-by-id T` ends the agent. Do it once the agent is finished and the user
  doesn't want it kept.

### Interactive program (REPL, TUI, login)

```bash
id=$(zellij run --no-focus -d down -n py -- python3 -q)
until zj read "$id" | grep -q '>>>'; do sleep 0.3; done     # wait for the prompt, not a fixed sleep
zellij action paste -p "$id" $'x = 6*7\nprint("answer", x)'
zellij action send-keys -p "$id" Enter; zellij action send-keys -p "$id" Enter   # 2nd ends the block
zj read "$id" -n 6
zellij action send-keys -p "$id" "Ctrl d"; zellij action close-pane -p "$id"
```

- `write-chars` types text literally, and a `\n` in it presses Enter. `paste` is bracketed paste,
  for multi-line text. `send-keys` takes key names: `Enter`, `Tab`, `Esc`, `Up`, `"Ctrl c"`,
  `"Ctrl d"`, `"Alt b"`, `F1`.
- `"Ctrl c"` interrupts the running command; the shell then reports exit 130.
- A login that needs the human (browser auth, 2FA): suggest they type `! <command>`, or name the
  tab and pane it's waiting in. Don't move their view there.

### Command in a shell pane you created

`zj sh ID 'cmd' --timeout 120` prints `exit=N`. It uses the shell's OSC 133 markers when the
pane reports them (`command_state.reports_markers`), and otherwise
queues a sentinel `echo` behind the command and watches for its output. It refuses a pane that's
busy or has exited.

### Look at other panes and other Claudes (read-only)

`zellij action list-panes -a -j` or `zj state ID` shows each pane's title, command, cwd, exit
status and `attention`. For a Claude Code pane, `program_status` shows what it's doing (`msg` is
its current action). Reading is fine. Typing into those panes isn't, unless the user asks (rule 5).

### Sessions

- List: `zellij ls -n` (`EXITED` sessions can be resurrected), or `zellij ls -n -s` for names only.
- Target another session: `zellij -s NAME action …`, `zellij -s NAME run …`, `zj -s NAME …`.
- For work that should outlive this terminal, start a detached session from a layout:
  `zellij attach -b -c claude-<task> options --default-layout /path/layout.kdl`. The user can
  attach to it later with `zellij attach claude-<task>`. Prefix your session names with `claude-`.
- A session with **no attached client** behaves differently. `action new-tab` returns an id, but
  the tab closes at once, and `current-tab-info` errors. Define tabs in the layout file, and add
  panes with `zellij -s NAME run …`, which land in the first tab. `zj tab` refuses to run here.
- End a session with `zellij kill-session NAME` (stops it), then `zellij delete-session NAME`
  (forgets it); `delete-session -f` does both. Only end sessions you created.

### Version gaps

The `zellij` on PATH and the server running a session can be different versions, for example a
desktop app serving sessions at 0.46.0 next to a 0.46.1 CLI from Homebrew. When a newer
subcommand reaches an older server, it fails with *"This session could not read the request. It
may be running a different version of Zellij"*. That's a version gap, so don't retry. For
example, `zellij events` needs a 0.46.1 server, so poll `list-panes` instead. For any flag not
covered here, run `zellij action <cmd> --help` first, because flags change between releases.
