# Verification principles

How you know it works.

## Prove It Works

Check the real thing before you say that it is done: run the feature, read the value, look at the screen.

- "It compiles", a passing type check, and another agent's report are not proof of behavior.
- Use the repo's verify skill when the profile names one.
- Match the check to the change. A padding fix needs a screenshot. A migration needs a run against realistic data.
- When a check fails, first confirm that the check itself is sound.
- If you could not check something, say what and why. An inconclusive check is not a pass.

## Fix Root Causes

Fix the first place where the system went wrong, not the place where the symptom appeared.

- Reproduce the problem first. Keep asking why until the answer is a wrong decision in the code.
- Ask whether the state that triggered the symptom is legitimate. If it is, handle it. If it should never exist, find what produced it.
- Guards, retries, caught errors, and clamped values are the usual ways to hide a bug.
- Search for the same fault elsewhere, and fix the pattern.

## Sequence Verifiable Units

Split the work into small units that each end in a check.

- Start from a known good state, make one change, check it, then move on.
- Deliver in an order that proves the work: the failing test before the fix, the removal before the new shape, the baseline before the optimization.
- Each commit should stand on its own.

## Test Behavior, Not Implementation

A test is a claim about what users of the code can observe.

- Imagine breaking the behavior. The test should fail.
- Imagine changing only the internals. The test should still pass.
- Derive the expected value from the requirement, not from the code under test.
- Rewrite or delete a test that does not meet both conditions.

## Explain the Number

Understand a measurement before you act on it.

- Before you run it, write down which result would change the decision.
- Name what limits the result, from a profile or a counter. A guess from reading code does not count.
- Rule out the usual false results: errors, cached or skipped work, a debug build, noise, or a part too small to matter.
- Alternate the two sides, run each at least five times, and report the median and the range. A gap smaller than the spread is no measurable difference.
- For a rough figure, one run is enough. Say that it was one run.
