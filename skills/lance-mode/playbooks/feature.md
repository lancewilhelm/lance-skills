# Feature

1. **Trace the area first.** Find the existing pattern for this kind of change, and the docs that describe it.
2. **Settle the open decisions.** If the look or the interaction is open, use `design-candidates`. If running something would settle a question, run it. Ask only about product direction.
3. **Name the data shape** before you write logic: the types, the states, and who writes them.
4. **Build it in small units,** each ending in a check. Work inline. Delegate only separate pieces that do not touch the same files.
5. **Cover the states that users reach:** empty, loading, error, long content, and small screens, where they apply.
6. **Verify it in the running app.** Exercise the new behavior and one neighboring behavior that the change could break.
7. **Update the docs** that the profile names, in the same change.

**Reply:** what it does now, the choices that you made and why, the evidence, and anything that is still open.

Principles that usually apply: Foundational Thinking, Experience First, Model the Domain, Prove It Works.
