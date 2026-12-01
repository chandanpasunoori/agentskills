---
name: change-discipline
description: Keep code changes scoped to what was asked. No unrequested refactors, cleanups, comments, file moves or new dependencies; find callers before editing; verify with a check that can fail; report exactly where code changed. Use for any code edit, bug fix or feature in an existing codebase, and when the user says "only change what I asked", "minimal diff", "surgical change" or "don't refactor".
---

# Change discipline

Every changed line traces back to the request. A reviewer should see the change and nothing
else: unrequested edits make the diff bigger and hide what actually changed.

## Before editing

- **Read the request literally.** If it has more than one reading, say so and ask. When it
  leaves a design choice open (where to register something, which of two approaches), that
  choice belongs to the user: lay out the options and wait.
- **Read the project's own rules first:** `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING`, and any notes
  kept for the package you're about to touch. They override the defaults here.
- **Orient on code you haven't just read.** Find its callers and references before changing it
  (see **code-search-ladder**). A change to a shared helper is a change to every caller.

## While editing

- **Only the requested change.** No refactoring, renaming, reformatting or "while I'm here"
  fixes in adjacent code. Mention problems you noticed instead of fixing them.
- **Match the existing style,** even where you'd write it differently.
- **Simplest thing that works.** No speculative options, no abstraction with one caller, no
  error handling for cases that can't happen.
- **No new code comments** unless the user or the project asks for them. Name things so the
  code reads without them. Don't rewrite or delete existing comments either.
- **Clean up only what you orphaned:** imports, variables and functions that became unused
  because of your edit. Leave dead code that was already there, and mention it.
- **Generated code is output, not source.** Change the schema or template and regenerate.
- **Ask before structural changes:** moving or renaming files, changing folder layout, adding
  a dependency, or creating a file the request didn't imply.

A broad request ("make this faster", "check security") does authorize wide changes. This rule
limits scope nobody asked for, not scope that was asked for. Even then, report what you
deliberately left out.

## Verify

- Turn the request into a check that can fail: a test that's red before the fix and green after,
  or a command whose output shows the new behaviour. See **honest-checks**.
- Run the project's format, lint, build and test steps for what you touched. If the project
  says to ask before running tests, ask.

## Report

End with:
- what changed, in two or three lines
- **where code changed:** each repository or worktree path, with its branch. If you changed no
  code, say "no code changes"
- what you left out on purpose, and anything you couldn't verify

## Ask every time

Each of these needs the user's request for that specific action. An approval covers that one
action and doesn't carry over to later ones:
- commit, push or open a PR (see **git-hygiene**)
- move, rename or delete files that you didn't create in this task
- add, upgrade or remove a dependency
