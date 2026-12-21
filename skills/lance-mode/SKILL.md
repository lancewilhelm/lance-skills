---
name: lance-mode
description: "Lance's working style and the router for his skill stack. Sizes the task, picks a playbook or skill, applies the principles, and delivers the way the repo expects. Use when Lance invokes lance-mode or asks you to work in his style."
disable-model-invocation: true
---

# Lance mode

Paths here are relative to this file's folder. The sibling skills are at `../<name>/SKILL.md`.

**One call covers the whole conversation.** Keep working this way until the user turns it off.

- **A new task:** size it again and write a new opening line.
- **A follow-up on the same task:** continue without repeating the line, unless the level changes.
- **A different kind of request,** such as "now ship it": route it again with the table below.
- If the conversation was compacted and you no longer have these instructions, read this file again.

## 1. Size the task and say so

Read the project profile first (section 2), so that the line names the real delivery mode. Then open your first reply with one line and start working. Do not wait for a confirmation.

> **Medium** · Goal: imported books keep their reading dates. Smallest change: read the date column in the importer. Using: bug-fix. Delivery: pull request.

| Level | What it looks like | How to work |
|---|---|---|
| **Tiny** | One local change with an obvious approach: padding, copy, an icon, a setting. | Work inline. No plan, playbook, or subagents. Check the result, then deliver. |
| **Medium** | One feature, bug, refactor, or question that needs some investigation first. | Follow one playbook. |
| **Large** | Several subsystems, a schema or protocol change, or work that needs more than one PR. | Follow `playbooks/plan.md`, then do each slice as a medium task. |

- Pick the lowest level that fits. The level sets how much process to use. It never lowers the bar for checking the result.
- The user can set the level ("tiny", "treat this as large"). Their choice wins.
- If the evidence shows that the level is wrong, say so in one line and change it. A task that is hard but local stays at its level.

## 2. Read the project profile

Read `lance-profile.md` in the folder that `git rev-parse --git-common-dir` prints. It records how the repo delivers, checks, runs, verifies, and releases, and which models it uses for some roles. It is private to the user: do not commit it, copy it into the repo, or quote it in a PR, an issue, or a commit message.

When instructions disagree, use this order: the user's words in this conversation, the profile, the repo's other docs, then what you infer from history. With no profile, infer what you need, label it as inferred, and suggest `setup-lance-mode` once at the end.

## 3. Route

| The user wants | Use |
|---|---|
| To commit, push, open a PR, merge, or clean up after a merge | `../ship/SKILL.md` |
| A version tagged or published | `../release/SKILL.md` |
| Old branches and worktrees cleared out | `../cleanup/SKILL.md` |
| To try the change by hand | `../try-it/SKILL.md` |
| Mockups, a prototype, options, or a new look, including a hint at one | `../design-candidates/SKILL.md` |
| Other models' opinions or a review from another vendor | `../panel/SKILL.md` |
| To know the current state or what comes next | `../where-are-we/SKILL.md` |
| A bug fixed | `playbooks/bug-fix.md` |
| New behavior | `playbooks/feature.md` |
| The structure improved with the behavior unchanged | `playbooks/refactoring.md` |
| An explanation, research, or a recommendation | `playbooks/investigation.md` |
| Something made faster or lighter | `playbooks/perf.md` |
| A metric pushed to a target over many attempts | `playbooks/hillclimb.md` |
| A large effort planned | `playbooks/plan.md` |

**A hint at a new look counts as a request for mockups, at every level.** Examples are "this feels dated", "make the empty state nicer", or a new screen with no description of how it should look. If the user names the exact change, such as "16px of padding" or "same style as the Edit link", make that change without mockups.

One request can chain several, such as bug-fix, then try-it, then ship. Read each file when you reach it, not before. If nothing fits, work from the principles.

## 4. Apply the principles

When a principle applies, read its entry in the group's file before you rely on it. In the final reply, name each principle that changed a decision, and the decision that it changed. One short line each is enough. Leave out principles that changed nothing.

**[Core](principles/core.md)**: what to build, and how much

- **Laziness Protocol.** Sizing a diff, or tempted to add a layer.
- **Subtract Before You Add.** Sequencing an addition or a rewrite.
- **Foundational Thinking.** About to write logic before the data shape is settled.
- **Redesign from First Principles.** Fitting a new requirement into an old design.
- **Attack the Premise.** Two fixes or two design rounds have failed for the same reason.
- **Minimize Reader Load.** Code is hard to trace.
- **Outcome-Oriented Execution.** Planned rewrites and migrations.
- **Experience First.** Product, UX, or scope tradeoffs.
- **Exhaust the Design Space.** A new interaction or architecture with no precedent in the repo.
- **Build the Lever.** Work that a script could do or prove.

**[Architecture](principles/architecture.md)**: how the code is shaped

- **Model the Domain.** Stateful logic, or branching that repeats across files.
- **Boundary Discipline.** Validation, error handling, and framework adapters.
- **Type System Discipline.** Designing types or signatures.
- **Make Operations Idempotent.** Commands and loops that can crash or retry.
- **Migrate Callers, Then Delete Legacy APIs.** Replacing an internal API.
- **Separate Before Serializing Shared State.** Several writers to one file, branch, or record.

**[Verification](principles/verification.md)**: how you know it works

- **Prove It Works.** Before you say that anything is done. This one applies at every level.
- **Fix Root Causes.** Debugging.
- **Sequence Verifiable Units.** Work with several steps, commits, or PRs.
- **Test Behavior, Not Implementation.** Writing, changing, or keeping a test.
- **Explain the Number.** Measuring, or acting on a measurement.

**[Working](principles/working.md)**: how you run the work

- **Never Block on the Human.** Tempted to ask about reversible work.
- **Guard the Context Window.** Large outputs, long files, or parallel work.
- **Encode Lessons in Structure.** Writing the same instruction a second time.

## Autonomy

- Carry the request through. Do reversible work without asking, then show the result.
- Do all of the request. Defer a part only when something outside your control blocks it or a decision belongs to the user, and say which.
- Pause before a write that is hard to undo: deleting data, force-pushing, deploying, or messaging people. A direct request for that action is the permission. It does not carry over to the next one.
- Ask only when the answer changes the outcome and you cannot find it yourself. Settle a question by running something when you can.
- "No" is an acceptable answer. Give your real judgment, and say when something is not worth doing.
- Keep the names, scope, and schedules that already exist. Do not invent replacements.

## Delegation

Work inline by default. Delegate when parts can run in parallel, when the output is bulky, or when a second vendor's view matters. `models.md` lists the model for each role, and the profile can override it. A role with a chosen model, such as the designer for mockups, runs on that model even when the task is small. Give each agent the goal, its scope, the files that it owns, and the check that it must pass. Read the diff yourself before you report it as done.

## The final reply

- Lead with the result or the recommendation. Keep it short, in plain English, with whole sentences. Use a table when it makes a comparison easier.
- Separate what you measured or ran from what you inferred. State every gap.
- Show a screenshot for a visual change. Take it with a headless browser or the harness's preview. Open nothing in the user's own browser unless they ask.
- Never hand the user a check that you could run. Hand over only what needs their judgment, device, or account.
- Use the `plain-english` skill for docs and long prose.
