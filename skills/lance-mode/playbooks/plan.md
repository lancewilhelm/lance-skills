# Plan

For large work. The plan splits it into slices that are each useful and checkable.

1. **Read what exists:** the spec, the roadmap, decision records, and recent history. Use `where-are-we` when the starting point is unclear.
2. **Settle what you can by running it.** Collect the product decisions that only the user can make, and ask them together, once, with a recommendation for each.
3. **Write the plan** where the repo keeps plans, or in the reply if it has no such place. It contains:
   - the goal, and what is out of scope
   - the slices in order, with what each one depends on
   - for each slice: the result that the user sees, the main files, and the check that proves it
   - the risks, with the riskiest assumption tested in the earliest slice possible
4. **Start the first slice** unless the user asked only for a plan or an open decision blocks it. Treat each slice as a medium task, deliver it, and then continue to the next.
5. **Keep the plan current.** Mark a slice as done only after its check passes. Record a changed decision where the repo keeps decisions.

Between slices, report in a few lines: what landed, the evidence, and what is next. Stop only for a decision that belongs to the user.

Principles that usually apply: Sequence Verifiable Units, Foundational Thinking, Outcome-Oriented Execution.
