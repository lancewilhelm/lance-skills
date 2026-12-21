# Models

These are the defaults for every repo. Edit a line here and every harness picks it up.

To choose the model for a role, use the first of these that names one:

1. The user's words, for that task only.
2. The **Models** line in the project profile, for that repo.
3. The table.

| Role | Runs on |
|---|---|
| Panel seats | `codex:gpt-6.2-sol` medium, `claude:opus` medium, `antigravity:gemini-4-neon` high |
| Code reviewer | `codex:gpt-6.2-sol` medium (if the author is a Codex model, use `claude:opus` medium) |
| Designer (mockups and prototypes) | `claude:opus` high |
| Code worker | `claude:opus` high |
| Bulk worker (searches, mechanical edits) | `claude:sonnet` medium |

## How to reach a model

If the session already runs on the chosen model, work inline. The effort setting alone is not a reason to delegate. Otherwise:

1. If the model belongs to your own vendor, use your harness's subagent tool.
2. Otherwise use T3 Code's `delegate_task`, with the chosen provider and model. `orchestrator_capabilities` lists the exact IDs. Pass the effort as `reasoningEffort` for Codex, `effort` for Claude, and `thought_level` for Antigravity.
3. If neither can run it, leave that seat out and say so. Do not replace it with another model without telling the user.
