# Hillclimb

One change, one measurement, then keep it or revert it.

1. **Agree on the metric.** Set the direction, the target, and the stop rule, such as "half the baseline, or ten attempts". Use a workload that reproduces the real complaint.
2. **Build the measurement.** One command prints the metric, the error count, and the amount of work done. Confirm that it tells a known good case from a known bad case. Then freeze it, and record the baseline.
3. **Keep a log** outside the repo, with one row per attempt: the hypothesis, the change, before, after, and the verdict. Read it before each attempt.
4. **Loop.** Each hypothesis names a specific mechanism. Make the change, measure it, and run the regression tests. Keep it only if it beats the noise and the tests pass. Commit each change that you keep.
5. **When progress stalls,** try a different kind of change before you conclude that you are done.
6. **Stop at the stop rule.** Do not loosen it to finish. Drop a gain that breaks behavior.

**Reply:** baseline to final, the attempts that you kept and reverted, the path of the log, and the best idea that is left.

Principles that usually apply: Explain the Number, Build the Lever, Sequence Verifiable Units, Attack the Premise.
