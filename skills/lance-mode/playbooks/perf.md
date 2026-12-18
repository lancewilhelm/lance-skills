# Performance

1. **Reproduce the slow case** with realistic data, and measure a baseline on the path that the user waits for.
2. **Profile it.** Name what limits the result before you choose a fix.
3. **Choose the cheapest kind of fix that meets the target,** in this order: do not do the work, do it once, do it less often, do it later, do it in the background, do it in parallel, do it cheaper.
4. **Change one thing, then measure again** the same way. Revert a change that does not beat the noise.
5. **Confirm that the output is still correct.** Faster and wrong is a failure.

For repeated attempts against a target, use `hillclimb.md`.

**Reply:** the baseline, the new number, the number of runs and the range, what limited it, and what limits it now.

Principles that usually apply: Explain the Number, Laziness Protocol, Prove It Works.
