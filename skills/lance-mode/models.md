# Models

This is the only place where the stack names models. Edit a line here and every harness picks it up.

| Role | Runs on |
|---|---|
| Panel seats | `codex:gpt-6.2-sol` medium, `claude:opus` medium, `antigravity:gemini-4-neon` high |
| Code reviewer | `codex:gpt-6.2-sol` medium (if the author is a Codex model, use `claude:opus` medium) |
| Designer | `claude:opus` high |
| Code worker | `claude:opus` high |
| Bulk worker (searches, mechanical edits) | `claude:sonnet` medium |

## How to reach a model

1. If the model belongs to your own vendor, use your harness's subagent tool.
2. Otherwise use T3 Code's `delegate_task`, with the provider and model from the table. Pass the effort as `reasoningEffort` for Codex and `thought_level` for Antigravity.
3. If neither can run it, leave that seat out and say so. Do not replace it with another model without telling the user.

A model that the user names for a task replaces the line for that task only.
