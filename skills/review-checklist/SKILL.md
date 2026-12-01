---
name: review-checklist
description: What to look for when reviewing a pull request, in priority order. Ask whether the change needs to exist at all, then correctness, security and authorization, data, consumer contract, and conventions. Plus how to write comments a busy author can act on, and never posting or submitting without the user's say-so. Use when reviewing a PR or diff, drafting review comments, or checking a change before merge. If the repository ships its own review checklist, apply it on top of this one.
---

# Review checklist

Do the full analysis first, then write it up briefly. Depth of review and length of comments
are separate things.

## Order

**Premise, correctness, security, data, consumer contract, conventions, performance.** If the
repository has its own checklist or conventions doc, load it first so its rules are in scope.

### 1. Premise: does this need to exist?

Ask this for every new mechanism, field and error path *before* auditing whether it works. A
polished correctness finding on a feature that shouldn't ship is wasted review.
- Is the mechanism needed, or does something downstream already handle it?
- A new field or response shape with no visible consumer: what reads it?
- Should this path be an error at all, given how critical the step is? A non-critical lookup in
  a critical flow should fall back, not fail.
- When rejecting an approach, name the alternative that removes the need for it.

### 2. Correctness

- **A code comment is a claim under review, not evidence.** When it says the code prevents X,
  check that it does.
- **Condition creep:** a clause appended to an existing boolean chain, or a new flag threaded
  into a shared eligibility or precedence helper. Every other caller changes too.
- Nil and empty handling, including projections that leave a pointer field nil.
- Units and scale (bytes vs GB, seconds vs ms): trace the actual value through.
- Time-dependent logic keyed to process start, a fixed day of the month, or call timing.
- Logic that can never run: identifiers that don't match where they're compared (lease ids, job
  names, event types), and conditions that can't be true.
- Concurrency: a wait group never waited on, work marked done before its goroutines or tasks
  finish, read-modify-write races.
- Ordering and priority: a new rule that outranks admin overrides or blocking conditions.
- Error paths: raw internal errors returned to clients, wrong return values on error, an error
  branch with no log line, a log call that references a nil error.

### 3. Security and authorization

- A permission granted at account or tenant level with no check that scopes it to the caller:
  can one user change another user's data?
- Mutating endpoints that only require read-level access.
- Handler-side checks and the declared access rule disagree.

### 4. Data

- Hardcoded table or collection names where the codebase has shared constants, and lookups
  that use the constant in some places but not others.
- Update results checked by **modified** count where **matched** count is what matters.
- Read-modify-write of a whole array or document, then a full overwrite: concurrent calls lose
  data. Prefer atomic operators.
- Writing to the wrong store, or to a new collection or table that nothing reads.
- Data freshness: how is this kept current for every day in the backfill window?

### 5. Consumer contract

- How will the UI or client handle the new shape, early return or error?
- Lossy values: a generic `"OK"` event type that tells receivers nothing.
- The same type defined twice with fields that have drifted apart.
- Release order: which component has to ship first, and what breaks in between?

### 6. Conventions and hygiene

- Names shown to customers: no internal codenames, vendors or infrastructure. User-facing errors
  are generic and point to the product's support contact.
- Casing and naming per the language (unexported identifiers lowercase). No shouting in log
  messages.
- Files that shouldn't be in git: generated output, build artifacts, local config.
- Typos, including in enum values, event types and the PR title.
- Reinventing what exists: a new cache, worker pool or HTTP client where a shared one or a
  semaphore fits. Hardcoded values that duplicate a shared constant, or two different values for
  the same thing.
- **A disabled lint rule is not permission.** Rules switched off for legacy code don't license new
  code to break the convention.
- Stale idioms when the toolchain is newer.
- Test integrity: commented-out dependencies that make a subset pass, and failures that don't fail
  loudly.

### 7. Performance

An extra database or network call on a hot path, or work repeated per item that could be done
once.

## Writing comments

- **One issue per comment, anchored to the line.** Split unrelated points.
- **One comment per occurrence.** Don't write "same on line N" when the other sites are in the
  diff. The exception: one structural fix repeated across sibling functions of the same shape can
  take a single comment ending "same in X, Y, Z".
- **State the defect, then the fix.** Short, no preamble, no praise, no hedging on the verdict.
  If you didn't trace a fact all the way, say so and invite correction on that fact.
- **A pointed question often beats a statement:** "what reads this field?" makes the author check.
- Explain the mechanism only when the bug is subtle, in a clause or two. Don't restate the diff.
- PR-level notes (release order, failing checks, a stale spec, missing issue link) go in the
  review body, addressed to the author.
- No em dashes, emoji or severity badges inside comments.

## Ask every time

Never post or submit a review unless the user asked for that specific review to be posted.
- Post the comments as a **pending** review (with the GitHub API, omit `event`). The user
  reads it over and submits it themselves.
- Re-check the PR's head commit right before posting, and anchor comments to lines that are in
  the diff.
- Approving, requesting changes, merging or closing is the user's call, every time.
