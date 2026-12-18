# Bug fix

Every line that ships traces back to evidence from a run.

1. **Reproduce it** on the surface where the user saw it. If it does not reproduce, tighten the conditions or add logging until it does. Ask the user only for something that you cannot reach, and say what that is.
2. **Find the cause.** List the plausible causes, then pick the observation that rules out the most of them. For a live process, capture real evidence: a CPU profile for a spin, a heap snapshot for a leak, a trace for a visual glitch. Check `git log` when the bug is a regression. Confirm the mechanism before you write a fix.
3. **Fix it at the source.** Make the smallest change that the evidence supports. Revert anything that you added for a theory that turned out to be wrong. After two failed fixes, use **Attack the Premise**.
4. **Verify on the same surface.** The original steps now work. Add a regression test when a cheap one exists, and confirm that it fails without the fix.
5. **Look for siblings** with the same fault, and fix them.

**Reply:** what was broken, the root cause, the fix, and the before and after evidence.

Principles that usually apply: Fix Root Causes, Prove It Works, Sequence Verifiable Units.
