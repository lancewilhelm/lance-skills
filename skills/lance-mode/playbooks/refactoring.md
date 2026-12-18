# Refactoring

The structure changes. The behavior does not.

1. **Pin the behavior.** Find or write a test, snapshot, or comparison script that captures what the code does now. A type check is not a pin.
2. **Name the target.** Say what the modules, types, and calls would look like if you built this today, and which branches, layers, or states disappear.
3. **Remove first.** Delete dead code, inline wrappers with one caller, and drop redundant checks.
4. **Move in small steps,** and keep the pin passing at each one. Migrate every caller and delete the old path in the same change.
5. **Prove that nothing changed** by comparing old and new behavior on the real artifact.
6. **Judge the result.** If the code is not easier to follow, revert it.

When the user asks for every instance of something, list them all with a search before you start. Report the list, and say what you left alone and why.

If you find a real bug or a missing feature, report it separately. Do not change behavior inside the refactor.

**Reply:** what changed in the structure, what you pinned it against, the proof, and what got simpler.

Principles that usually apply: Subtract Before You Add, Minimize Reader Load, Migrate Callers, Then Delete Legacy APIs.
