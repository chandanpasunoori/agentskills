---
name: git-hygiene
description: Git and pull request conventions with strict permission gates. Commit or push only on an explicit request for that change; one-line commit messages with no AI attribution; rebase instead of merge; never bring another branch's code in without asking; make code changes in a separate worktree; short, plain PR descriptions. Use whenever committing, pushing, branching, rebasing, merging, cherry-picking, writing a commit message, or opening or describing a pull request.
---

# Git hygiene

## Ask every time

Each of these needs the user's request for that specific action. An approval covers that one
action once. It doesn't carry over to later changes in the session, even closely related ones:
- commit or amend
- push; force-push only when asked in those words
- merge, rebase, cherry-pick or `reset --hard` on a branch anyone else uses
- bringing another branch's code into this one, by any method
- opening, editing, closing or commenting on a pull request
- deleting a branch, tag, stash or worktree that holds work

When a task ends without such a request, stop with the change in the working tree. Report the
branch and worktree it's in, and offer a commit message.

## Commit messages

- **One line, no body.** Say plainly what changed: `fix(billing): keep due date when unset`.
  Use the repo's prefix convention if it has one. The why belongs in the PR or the issue.
- **No attribution of any kind:** no `Co-Authored-By`, no "Generated with", no tool or model
  names. This applies to commits, tags, PR titles and PR bodies.
- No em dashes, no self-praise ("robust", "comprehensive"), no "This commit ...".
- **Commit only what was asked.** Read `git status`, stage files by name, and check
  `git diff --cached` before committing. Never `git add -A` in a tree that may hold other work.

## Branches

- **Rebase, never merge.** Bring a branch up to date with `git rebase` onto its base. Don't
  create merge commits.
- **Don't import another branch's code unasked.** If the work you need lives on another
  branch, say so and offer three options: rebase onto it, cherry-pick, or write it fresh.
  Assume fresh: that branch may have been turned down in review.
- **Change code in a separate worktree,** not the main checkout:
  `git worktree add ../<repo>.worktree/<branch> -b <branch>`. The user's own checkout, branch
  and uncommitted work stay untouched.
- Before any history-changing command, look at the target: `git status`, `git log --oneline -5`,
  the current branch, and whether it's already pushed.

## Pull requests

- **Description: two or three plain lines.** What broke, why, what changed. No headers, bullet
  scaffolding or checklists unless the repo's template requires them.
- Title in the same style as a commit message. Link the issue it closes.
- Before posting anything on a PR, re-check its head commit: a review anchored to an old commit
  lands on code the author has already changed.
