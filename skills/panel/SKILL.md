---
name: panel
description: "Ask models from several vendors the same question independently, then compare their answers and give one verdict. Use when the user wants a second opinion, a cross-model review, or to hear what Codex, Claude, or Gemini thinks."
---

# Panel

The value is independence. Every seat gets the same brief, and none of them sees your opinion or another seat's answer.

## 1. Choose the mode and the seats

| Mode | For | Seats |
|---|---|---|
| **Opinion** (default) | A decision, a design, or a plan | All panel seats |
| **Review** | A diff or a PR | One reviewer from a different vendor than the author. Use all seats when the user asks for a panel review or the change is hard to undo. |

Seats come from `../lance-mode/models.md`. Models that the user names replace them.

## 2. Write one brief

Include the goal, the question, the constraints, the paths to read, and the shape of the answer. Put it in neutral terms. Leave out your preferred option, your suspicions, and any hint about the answer that you expect.

- **Opinion:** ask for a recommendation, the strongest reason against it, and what would change the answer.
- **Review:** give the intent of the change and the diff. Ask for problems that break that intent, each with a file, a line, and a way to reproduce it. Say that "no findings" is a valid answer. Leave style out.

Every seat is read-only. If one has to run code, give it its own worktree.

Do not send secrets or private data. The brief goes to other vendors.

## 3. Run them at the same time

Start every seat together and let them finish. If one fails, continue with the others and say which one is missing. Do not replace it without saying so.

## 4. Judge the answers

You own the verdict. Do not count votes.

- Check each claim that matters against the code or the source. Reproduce a review finding before you accept it.
- Agreement is a signal, not proof, because models share blind spots.
- Where they disagree, find the fact or the assumption that separates them, and settle it with a run if you can.

## Reply

Lead with your verdict. Then give a short table with each seat's position and its best point, followed by what you checked, what you rejected and why, and any question that is still open.

For a review, list the confirmed findings by severity. Fix them if the user asked for that. Otherwise stop there.
