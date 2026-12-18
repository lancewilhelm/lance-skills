# Core principles

What to build, and how much of it.

## Laziness Protocol

Make the smallest change that solves the problem.

- Prefer deleting code to adding it, and a few plain lines to an elegant framework.
- Make each decision in one place and pass the result along. Do not repeat the same choice in several files.
- The smallest change is measured against the whole request. Leaving part of the request out does not make the diff lazy. It makes it unfinished.

## Subtract Before You Add

Remove complexity first, then build on the simpler base.

- Delete dead code, redundant validators, and stale references before you add the new part.
- Design for usage that you have observed, not for edge cases that you imagine.
- Leave the design slightly simpler than you found it.
- When a reference says nothing new, delete it. Do not leave a stub.

## Foundational Thinking

Settle the data shape before you write the logic.

- Define the core types, trace how each one is read and written, and choose structures that match the common paths.
- Put shared groundwork (types, tests, CI) first, because it helps every later step.
- Ask what happens if another actor changes this state at the same time. If the answer is not "nothing", isolate it.

## Redesign from First Principles

Do not bolt a new requirement onto an old design.

- Read every affected file first. Then ask what you would build today if this requirement had always existed.
- Carry the change through every reference: types, docs, examples, and the reasons given in comments.
- Think through the whole redesign, then deliver it in small steps.

## Attack the Premise

When two attempts fail for the same reason, suspect what they have in common.

- Write down the one sentence that every failed attempt assumed.
- Find an observation that would differ if that sentence were false, and make that observation.
- Do not start a third attempt before you have tested the premise.
- This applies to design too. After two rounds that miss, stop adjusting and question the direction.

## Minimize Reader Load

Reader load has two parts: the layers to trace, and the state to remember. Reduce both.

- Inline wrappers with one caller, adapters with one implementation, and methods that only forward.
- Prefer return values to mutation, locals to fields, and derived values to synchronized copies.
- The test: can a new reader answer "where does this come from?" and "what can change it?" in 30 seconds?

## Outcome-Oriented Execution

In a planned rewrite, aim for the final design. Do not polish the states in between.

- Compatibility code for a temporary state tends to become permanent. Avoid writing it.
- Planned breakage is acceptable when it is scoped, reversible, and declared in advance.
- Keep the most useful checks running during the work, and run everything at the end.
- This does not apply to anything that outside users depend on.

## Experience First

When convenience for the implementer conflicts with delight for the user, choose delight.

- Every feature, control, and option has to justify its place. Three polished features beat ten rough ones.
- Get the details right: spacing, alignment, transitions, feedback, and error states.
- Match the product's existing visual language before you invent a new one.
- The user is whoever consumes the work. For an internal API, that is the next developer.

## Exhaust the Design Space

When a decision has no precedent in the repo, build two or three real alternatives and compare them side by side.

- The alternatives must differ in approach, not only in color or spacing.
- Use throwaway code. The result is the decision.
- Use `design-candidates` for anything visual.

## Build the Lever

When a script could do the work or prove it, write the script.

- Do the first unit by hand. Then build the tool and confirm that it reproduces that unit.
- Make it safe to run twice, and keep it as small as the job allows.
- Commit it only when the work will outlive the session.
- Skip it for a couple of obvious edits.
