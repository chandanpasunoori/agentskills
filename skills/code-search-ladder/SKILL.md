---
name: code-search-ladder
description: Find and trace code with the cheapest tool that answers the question. rg for text, ast-grep for structure, the language server or compiler for meaning (callers, definitions, implementations, types). Use when locating a symbol, finding callers before an edit, auditing a pattern across a codebase, mapping how an area fits together, or answering "where is X defined or used".
---

# Code search ladder

Climb only as far as the question needs: `rg` → `ast-grep` → language server or compiler.
Confirm the exact `file:line` before editing it.

## 1. rg: text

Fastest for strings, routes, config keys, log messages, struct tags and error text. It
respects `.gitignore`, so build output is skipped.

```bash
rg -n 'ErrNotFound' src/                       # where a string appears
rg -l 'bson:"onboarding' internal/              # which files own a schema field
rg -n --glob '!**/generated/**' 'loadConfig'    # leave generated code out
rg -n -t rust 'panic!|todo!|unreachable!'       # one language only
rg --files src/ | rg _test                      # list files, then filter
```

## 2. ast-grep: structure

Use it when text search is too noisy: call sites rather than strings, a specific code shape,
or matches across formatting differences. `$X` matches one node, `$$$` zero or more.

```bash
ast-grep -l go   -p 'go $FN($$$)' internal/                 # fire-and-forget goroutines
ast-grep -l go   -p 'viper.GetString($KEY)' internal/       # every config key read
ast-grep -l rust -p '$X.unwrap()' src/                      # panics in the request path
ast-grep -l rust -p 'impl $TRAIT for $T' src/               # every implementation
ast-grep -l ts   -p 'console.log($$$)' src/                 # leftover logging
ast-grep -l py   -p 'except: $$$' .                         # bare excepts
```

## 3. Language server or compiler: meaning

It's the source of truth for "what will my change touch", and it sees your branch and
uncommitted edits. Use the editor's LSP tool when you have one. CLI equivalents:

```bash
gopls references -d path/file.go:#<offset>     # who calls this
gopls implementation path/file.go:#<offset>    # who implements this interface
cargo check / tsc --noEmit / mypy              # let the compiler answer type questions
```

Prefer it over grep for renames, finding callers, interface implementations, and confirming a
symbol is dead before removing it. Never guess at a type or borrow-checker error: run the
compiler and read it.

## Rules

- **Skip what isn't source:** generated code, build output (`target/`, `dist/`, `build/`),
  `node_modules/`, `vendor/`. Search generated code only when the question is about the
  generated bindings, and never propose edits there.
- **Never `grep -r` the repo root** of a project with large build directories. Use `rg`, which
  honours `.gitignore`.
- **Prefer a one-line structural query to reading whole files.** For a small codebase, reading
  the directory can be fine. For a large one, query first.
- **Search for the key, not the name you expect.** Registries and routers often map a config
  name to a type with a different name. Find the registration line, then open what it points to.
- **"Not found" can mean the wrong method.** Before calling something unused, ask whether a
  caller could reach it in a way this search misses: reflection, string-built names, config
  files, IP literals, another repository.

## Orientation map

Keep a short map of each repository in its `CLAUDE.md`, so the next search starts from the
right place:
- entry points: which binary serves the API, and which runs the background jobs
- request path: route → handler → access rule → data layer
- where the API contract lives, and where code is generated from it
- the one place data access goes through, and where shared names and constants are declared
