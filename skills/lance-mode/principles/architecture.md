# Architecture principles

How the code is shaped.

## Model the Domain

Put the domain in a data structure instead of spreading it over conditionals.

- Use a state machine instead of several booleans, a registry or a tagged union instead of repeated branching, and an index or a queue where the access pattern calls for one.
- Warning signs: an if/else chain gains another branch, or a second boolean has to stay in sync with the first.
- Keep boring code when the shape is clear and local. A structure that removes no branches and no invalid states is not worth adding.

## Boundary Discipline

Validate data where it enters the system, then trust it.

- Boundaries are CLI arguments, config files, the network, external APIs, and stored data. Parse raw data into domain types there.
- Inside the boundary, do not validate again and do not add redundant null checks.
- Keep business logic in pure functions, with a thin shell that calls them. Keep framework and transport types out of the public interface.

## Type System Discipline

Let the compiler reject what should never happen.

- Make illegal states impossible to represent, and handle every variant.
- Give two values with different meanings different types, even when both are strings.
- Treat external data as untyped until it is parsed.
- When a schema already defines a shape, derive the type from the schema.

## Make Operations Idempotent

An operation should reach the same end state however many times it runs, and wherever the last run stopped.

- Read the current state, compare it with the goal, and apply only the difference.
- Make leftovers recognizable: a stale lock, a temporary file, a half-written record. Write to a temporary path, then rename it.
- The test: what happens if this runs twice? What if it crashed at each possible point?

## Migrate Callers, Then Delete Legacy APIs

When you replace an internal API, move every caller and delete the old API in the same change.

- Do not keep old and new paths side by side.
- Update tests to the new contract, and delete tests that only protected the old internals.
- Check strings, docs, and config as well, because a rename tool misses them.
- This does not apply when outside users depend on the old API. They need a deprecation path.

## Separate Before Serializing Shared State

When several actors write to one thing, first ask whether they need to share it.

- By default, give each actor its own file, branch, key, or folder, and merge when reading.
- If one shared target is truly required, enforce the order with a lock, a single writer, or compare-and-swap.
- An instruction such as "do not edit at the same time" is not concurrency control.
