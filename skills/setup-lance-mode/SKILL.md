---
name: setup-lance-mode
description: "Set up a repo for lance-mode. Detects how the project delivers, checks, runs, verifies, and releases, asks about what it cannot detect, and records the answers in a project profile. Run once per project, and again when the workflow changes."
disable-model-invocation: true
---

# Set up Lance mode

The result is a short private file, `lance-profile.md` in the folder that `git rev-parse --git-common-dir` prints. `lance-mode`, `ship`, `release`, `try-it`, and `where-are-we` read it. Git never commits it, other people who work on the repo never see it, and every worktree of the clone can read it.

Setup changes nothing in the working tree. Leave `AGENTS.md`, `CLAUDE.md`, and `.gitignore` alone.

## 1. Detect

Read before you ask. Change nothing in this step. If a profile already exists, start from it and look for what has changed since.

| Field | Where to look |
|---|---|
| Ownership | `gh repo view --json nameWithOwner,viewerPermission,isFork,visibility`, `git remote -v` |
| Delivery | `AGENTS.md`, `CONTRIBUTING.md`, the PR template, and whether recent commits on the default branch came from merged PRs or direct pushes |
| Merge | `gh repo view --json squashMergeAllowed,mergeCommitAllowed,rebaseMergeAllowed,deleteBranchOnMerge`, and recent merge commits |
| Commit style | The last 20 commit subjects |
| Checks | `package.json` scripts, `Makefile`, and the CI workflows |
| Run | The documented dev command, its port, and where its data lives |
| Verify | `.claude/skills/verify-*`, `.agents/skills/verify-*`, and browser or integration suites |
| Release | Tags, GitHub releases, release docs, and what the release workflows trigger on |
| After merge | Workflows that run on a push to the default branch, and what they publish |
| Docs | Which docs the repo says to update with each change |
| State | The spec, roadmap, decision log, or issue tracker that says what is next |

Run the main check command once to confirm that it works. Do not run anything that deploys, publishes, or writes to real data.

## 2. Show the draft and ask once

Show the filled-in profile, and mark each value as **found** (with its source) or **guess**. Then ask about the gaps in a single round, with a recommended answer for each. These usually need the user:

1. **Delivery:** push to the default branch, or open a pull request? Are tiny changes different?
2. **Merge:** after CI passes, does the agent merge, or does the user?
3. **Real data:** may `try-it` use the user's real data folder, a copy, or only synthetic data?
4. **Release:** may the agent publish when it is asked to cut a release, or does it stop at a draft?

Skip a question that the repo's docs already answer. If the docs and the history disagree, point that out and ask which one is right.

## 3. Write it

Write the file to the path that this prints:

```bash
echo "$(git rev-parse --path-format=absolute --git-common-dir)/lance-profile.md"
```

Keep only the fields that apply. Point to an existing doc or command instead of copying it. Local paths and hostnames are fine here. Passwords, tokens, and keys are not.

```markdown
# Project profile

- **Delivery:** pull request. Branch from `main` as `feat/`, `fix/`, or `docs/`.
- **Merge:** the agent merges with a merge commit after CI passes, when asked.
- **Commits:** Conventional Commits.
- **Checks:** `pnpm test && pnpm typecheck && pnpm lint`
- **Run:** `pnpm dev`, then open http://localhost:3000. Use synthetic data only.
- **Verify:** the `verify-delb` skill.
- **After merge:** `docker-image.yml` publishes the `edge` image.
- **Release:** follow `docs/developing/releasing.md`. Stop at a draft until told to publish.
- **Docs:** `docs/using/` and `docs/developing/reference/`, in the same change.
- **State:** GitHub issues and milestones.
```

On a later run, update the lines that changed and keep the rest, including lines that the user added by hand. If the profile and the repo's own docs disagree, show the user both lines.

## 4. Check and hand back

Read the file back. Confirm that every path, command, and skill that it names exists. Confirm that `git status` is the same as before you started. Show the final profile and its path.

The file belongs to this clone. A fresh clone or another machine needs its own copy or another setup run. Say so once, the first time that you set up a repo.

If the repo has a user interface and no verify skill, say so and offer to write one. That is a separate task.
