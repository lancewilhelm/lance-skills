---
name: where-are-we
description: "Report where a project or a piece of work stands against its plan, and recommend what to do next. Use when the user asks where are we, what is left, what is next, or picks a project up again after a break."
---

# Where are we

This is read-only. Compare what was planned with what exists, then recommend one next step.

## 1. Set the scope

Decide whether the question is about this conversation's task, one effort, or the whole project. A question in the middle of a task is about that task. Answer it in a few lines from what you already know, after a quick `git status`.

## 2. Read the trail

- **Planned:** the spec, roadmap, plan, or tracker in the **State** line of the project profile (`lance-profile.md` in the folder that `git rev-parse --git-common-dir` prints). Otherwise look in `docs/`, the README, open issues, and milestones.
- **Done:** commits and merged PRs since the last release or the last visit.
- **In progress:** open PRs, unmerged branches, worktrees, uncommitted changes, and other threads on this repo, when the harness can list them.
- **Decided:** decision records and open questions.

Accept recorded decisions. Do not argue them again or redo finished work. Do check that "done" is true for anything that the next step depends on, because docs fall behind the code. When a doc and the code disagree, trust the code and report the doc.

## 3. Reply

1. **One or two sentences** on where it stands.
2. **A table:** each planned item with its status (done, in progress, not started, or dropped) and its evidence, such as a commit, a PR, or a file. Group finished items into one row when there are many.
3. **Loose ends:** stale branches, forgotten changes, failing checks, and outdated docs. Leave this out when there are none.
4. **Next:** one recommendation with its reason and its level (tiny, medium, or large), then up to two alternatives.

Leave out anything that does not help the user choose. Do not start the next step unless they asked you to continue.
