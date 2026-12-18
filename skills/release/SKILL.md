---
name: release
description: "Cut a version: decide whether a release is due, choose the number, write notes, publish, and confirm that the artifacts exist. Use when the user says cut a release, tag it, publish v1.2.0, or asks whether a release is due."
---

# Release

If the user is asking whether to release, answer with a recommendation and the reasons, then stop.

## 1. Learn the procedure

Read the **Release** line of the project profile (`lance-profile.md` in the folder that `git rev-parse --git-common-dir` prints) and the doc that it points to. If there is neither, read the release workflows and find out what starts them: a tag, a published GitHub release, a version change, or a manual run. The repo's written procedure overrides the steps below.

## 2. Check that it is ready

- The release commit is on the default branch, and its CI and its build passed.
- The list of changes since the last release is complete. Read the commits, not only the PR titles.
- Nothing half-finished is included. Look for open release blockers.
- If there are migrations, the upgrade from the last release was tested on disposable data.

Stop and report if one of these fails. Fix it only when the fix is small and clearly part of the request.

## 3. Choose the version

Use the number that the user gave. Otherwise follow the repo's own pattern. With semantic versioning, a breaking change is major, new behavior is minor, and the rest is a patch. State the number and the reason in one line and continue. Ask first if it would be a major version or the first stable one.

## 4. Write the notes

Start from the generated notes. Put a short summary at the top that covers what users will notice, what an administrator must do before updating, and known problems. Remove entries that mean nothing to a reader.

If the release changes what the README or the showcase images display, update them first and ship that change. Use synthetic data in images.

## 5. Publish

Save a draft first when the platform supports drafts, and read it back. Publish when the user asked for a release to be cut, tagged, or published, unless the profile says to stop at a draft.

Never move or reuse a published tag. If a published release is broken, fix the problem and publish a new version.

## 6. Confirm the artifacts

Watch the workflow until it finishes. Then check the published thing itself: the image tag and its platforms, the attached binaries, the signature, or the package page. Confirm that the stable or latest pointer moved, if it should have.

Do the follow-up steps that the repo documents, such as raising the version for the next development build. If other components have to be updated to match, such as a collector or a client, name them.

Do not update the user's own running installations unless they ask.

## Reply

Give the version, the link, the artifacts that you confirmed, what the user has to do to update, and any step that is still open.
