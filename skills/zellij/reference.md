# zellij reference

These notes were verified against zellij 0.46.1 (CLI) talking to 0.46.0 and 0.46.1 servers on
2026-11-29. For any flag not covered here, check `zellij action <cmd> --help`.

## Ids

- Panes are `terminal_N` or `plugin_N`. The two number ranges overlap (`terminal_0` and
  `plugin_0` can both exist), and a bare `N` means `terminal_N`. In `list-panes -j`, `.id` is the
  number and `.is_plugin` says which kind it is, so filter with
  `select(.is_plugin==false and .id==N)`.
- Tab ids (`tab_id`) are stable, while positions shift when tabs move or close. Use the `*-by-id`
  actions: `go-to-tab-by-id`, `close-tab-by-id`, `rename-tab-by-id ID NAME`.
- `$ZELLIJ_PANE_ID` is your own pane number, and `$ZELLIJ_SESSION_NAME` is the session. Find your
  tab with `zj self`.

## Creating

```bash
zellij run [--tab-id T] --no-focus [-d right|down] [-n NAME] [--cwd D] [-c] -- CMD ARGS   # → terminal_N
zellij action new-pane --no-focus [--tab-id T] [-d …] [-n NAME] [-- CMD]                 # shell if no CMD
zellij action new-tab --no-focus [--name N] [--cwd D] [-- CMD]                           # → tab id
zellij edit --no-focus FILE        # $EDITOR in a pane; check flags with `zellij edit --help`
```

Useful flags on `run` and `new-pane`:

- `-c` / `--close-on-exit`: remove the pane when the command exits. Without it, the pane stays
  "held", showing its exit status, and Enter reruns it.
- `-s` / `--start-suspended`: wait for Enter before starting. Use it when the user should start it.
- `--stacked`: open the pane in a stack.
- `-f`: floating pane, placed with `-x/-y/--width/--height` (integers or `%`).
- `-i`: in place of a pane (`--pane-id`); the replaced pane is suspended, or closed with
  `--close-replaced-pane`. Don't use it on panes you don't own.
- `--block-until-exit[-success|-failure]` (on `run`; `-b`/`--blocking` waits for the pane to
  close): the CLI waits, its exit code is the command's, and it prints no pane id.
- `--notify` and `zellij action watch-pane -p ID`: zellij's own notification to the human when the
  command ends or goes quiet. That's for the user. You learn about the exit through
  `--block-until-exit` or `zj wait`.
- `--name` on `new-tab` and `-n` on `run` set the title that `zj find` matches. Programs can
  retitle unnamed panes (Claude Code shows "Claude Code"), so name everything you create.

## Reading

```bash
zellij action list-panes -a -j        # every pane, all fields (-t tab, -c command, -s state, -g geometry)
zellij action list-tabs -a -j         # tabs: tab_id, position, name, active, pane counts, attention
zellij action list-clients            # CLIENT_ID, ZELLIJ_PANE_ID (what each human is looking at), command
zellij action current-tab-info [-j]   # the USER's active tab, not yours; errors with no client attached
zellij action dump-screen -p ID [--full] [--ansi] [--path FILE]
zellij action dump-layout             # the current layout as KDL
```

Pane JSON fields worth knowing:

| Field | Meaning |
|:--|:--|
| `title`, `terminal_command`, `pane_cwd`, `tab_id`, `tab_name` | identity |
| `exited`, `exit_status`, `is_held` | command panes: finished, and with what code |
| `is_focused`, `is_floating`, `is_fullscreen`, `is_suppressed` | layout state |
| `command_state.phase` | `Typing` (at the prompt), `Running`, `Finished`, `Unknown`. Only meaningful when `reports_markers` is true (OSC 133 shell integration). A `zellij run -- sh` pane always reads `Running`. |
| `command_state.last.{exit_code,ended_ms,duration_ms}` | last command typed into a shell with markers |
| `program_status[]` | statuses a program reports. Claude Code sends `{app:"claude-code", id:null, state:"Working"\|"Done", msg}`, and entries with an `id` are its background tasks. |
| `attention.status` | zellij's attention summary: `Idle`, `Working`, `Done`, … Tab-level counts include `needs_you`, `failed`, `done`, `working`, `quiet`, `new_output`. |

## Input

```bash
zellij action write-chars -p ID 'text'        # literal; \n = Enter
zellij action paste -p ID $'multi\nline'      # bracketed paste, then send Enter yourself
zellij action send-keys -p ID Enter           # also "Ctrl c", "Ctrl d", Esc, Tab, Up, "Alt Shift b", F1
zellij action write -p ID 27 91 65            # raw bytes, rarely needed
```

Always pass `-p`. Without it, input goes to whatever pane the user has focused.

## Closing and renaming

```bash
zellij action close-pane -p ID
zellij action close-tab-by-id T
zellij action rename-pane -p ID NAME
zellij action rename-tab-by-id T NAME
zellij action stack-panes -- terminal_3 terminal_4     # tidy several of your panes into one stack
```

## Streaming

- `zellij subscribe -p ID [-p ID2] -f json [--scrollback N]` emits a `pane_update` line per render,
  each with the **whole viewport** (`{"event","is_initial","pane_id","viewport":[…]}`). It's
  heavy, so use it only with a tight filter (for example through Monitor with `grep`). It works
  against 0.46.0 servers.
- `zellij events [-t pane_exited tab_closed …] [-p ID] [--tab-id T] [--no-initial-state]` emits
  JSON lines of session events (`pane_opened`, `pane_closed`, `pane_exited`, `pane_focused`,
  `tab_created`, `tab_closed`, `tab_focused`, `client_attached`, …) plus an `initial_state` with
  `panes`, `tabs` and `clients`. It **needs a 0.46.1 server** and fails against a 0.46.0 one
  with "This session could not read the request…".
- Some CLI calls attach briefly as a client: `new-tab` did, showing `client_attached` and then
  `client_detached`. Expect those events in a stream.

## Layouts (KDL)

Write layouts across several lines. Sibling nodes on a single line need `;` after each `}`, and
one-line layout strings are the usual cause of "Failed to deserialize KDL node".

```kdl
layout {
    tab name="build" cwd="/abs/project" {
        pane name="server" command="bun" {
            args "run" "dev"
        }
        pane split_direction="vertical" {
            pane name="tests" command="bun" close_on_exit=false {
                args "run" "test" "--watch"
            }
            pane name="shell"
        }
    }
    tab name="logs" {
        pane name="tail" command="sh" {
            args "-c" "tail -f /tmp/app.log"
        }
    }
}
```

- `command=` panes are held after exit. Add `start_suspended true` inside the block to wait for
  Enter.
- Use a layout to start a detached session (`zellij attach -b -c NAME options --default-layout
  FILE`). `new-tab --layout/--layout-string` in an attached session moves the user's focus (see
  SKILL.md rule 2).

## Sessions

```bash
zellij ls -n                      # all, with "(current)" and "(EXITED - attach to resurrect)"
zellij ls -n -s                   # names only
zellij attach -b -c NAME [options --default-layout FILE]   # create detached if missing
zellij -s NAME action list-panes -a -j
zellij -s NAME run -n x -- cmd    # lands in the first tab of a client-less session
zellij kill-session NAME          # stop
zellij delete-session [-f] NAME   # forget (-f: kill first); "not found" after a kill is fine:
                                  # a short-lived session may leave nothing to delete
zellij ls -n | grep -c NAME       # confirm it's gone (prints 0 and exits 1 when it is)
zellij action rename-session NAME # renames the session you're in; ask first
```

Never run these from the Bash tool: `zellij` with no subcommand, `zellij attach NAME` without `-b`,
`zellij watch`, `zellij terminal`. All of them are interactive and will hang.
