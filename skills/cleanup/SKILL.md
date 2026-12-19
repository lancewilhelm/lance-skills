---
name: cleanup
description: "Clear out stale git branches and worktrees, locally and on the remote, after proving that their work already landed. Use when the user says clean up branches, prune worktrees, delete merged or stale branches, or asks which branches are safe to delete."
---

# Cleanup

Stale means that the work is already on the default branch and nothing uses the branch or the worktree. Age alone does not make something stale.

`scripts/cleanup.py`, next to this file, does the proving and the deleting. Use it instead of judging branches by name. It needs `gh` for pull requests and remote branches.

## 1. Survey

```bash
python3 <this folder>/scripts/cleanup.py --repo <path>
```

This deletes nothing. It fetches, prunes the remote-tracking refs, and sorts everything into three groups:

| Group | Meaning |
|---|---|
| **STALE** | The work landed through a merged PR, a direct push, or a squash, and nothing uses it. |
| **DECIDE** | Commits that did not land, ignored files that may be the only copy, or a new worktree with no work of its own yet. |
| **KEEP** | Uncommitted files, a running process, a lock, an open PR, the main checkout, or a protected name. |

If the user asked about several projects, survey each one. If they only asked what is stale, report the groups and stop.

## 2. Look for what the script cannot see

If the harness can list threads or sessions, find the ones that are still open on this repo. Pass their branches or worktree paths to `--keep`, even when the work landed, because removing a worktree breaks the thread that runs in it. Also keep the worktree that you are working in.

## 3. Delete the stale group

A request to clean up is the permission to delete the STALE group, locally and on the remote. Do not ask again.

```bash
python3 <this folder>/scripts/cleanup.py --repo <path> --apply [--keep NAME ...] [--no-remote]
```

Use `--no-remote` when the user asked for local cleanup only. The script checks each item again before it deletes it, and it refuses an item that changed. Report a refusal. Do not force it.

If the main checkout is parked on a landed branch, has no uncommitted files, and nothing runs in it, switch it to the default branch, pull, and run the script once more. Otherwise leave it and say so.

## 4. Settle the DECIDE group

First find out what each item holds: read its commits against the default branch, its closed PR, or the names of its ignored files. Then ask about all of them in one question, with a recommendation for each. Delete only the ones that the user names:

```bash
python3 <this folder>/scripts/cleanup.py --repo <path> --apply --also NAME ...
```

Do not delete anything in the KEEP group. If uncommitted files look abandoned, say what they are and let the user decide.

## Never

Do not use `git worktree remove --force`, `rm -rf` on a worktree, or `git push --mirror`. Do not delete tags or stashes. Do not delete another person's branch, or a branch in a repo that belongs to someone else.

## Undo

`cleanup.log`, in the folder that `git rev-parse --git-common-dir` prints, records the commit of everything that was deleted. Restore a branch with `git branch <name> <commit>`, then push it if it was also on the remote. Git eventually discards commits that never landed, after about two weeks by default. Ignored files inside a removed worktree cannot be restored.

## Reply

Give the number of worktrees, local branches, and remote branches that you removed. Then list what still needs a decision, with your recommendation, and what you kept for a reason that the user may not expect. Do not list every deleted branch. Run the survey a last time and say whether the STALE group is empty.
