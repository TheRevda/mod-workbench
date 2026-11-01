# Notes on the design

## Why keep releases immutable?

When a balance value changes, the useful question is often “what changed between the version we tested and the one we shipped?” Reusing a version number makes that question harder to answer.

Each import records a SHA-256 hash of canonical JSON. Importing the same file again is a no-op. Importing different data under the same pack/version pair is an error. A new version keeps both revisions available for comparison.

The hash is an identity check, not a digital signature. It does not prove who authored a pack.

## Why validate in Python and constrain the database?

The Python validator can tell someone exactly where a mistake is: `creatures[0].abilities[0].cooldown`. That is a better editing experience than a database exception.

The database still has foreign keys, uniqueness rules and numeric checks. Those rules matter if someone opens the database directly or another importer is added later. Release insertion runs in one transaction, so a failed import cannot leave half a release behind.

Queries bind values instead of assembling SQL with string interpolation. File names and database paths are local CLI inputs; this is not a network service.

## Why a separate C++ core?

The calculation is kept apart from CSV parsing and command-line handling. The same small C++ function can be tested without launching the executable. It also leaves a straightforward path to embedding the calculation in a game-side tool later.

The simulator advances between attack opportunities rather than stepping through every rendered frame. When stamina is insufficient, it computes the wait needed for regeneration. Inputs must be finite; cooldown and duration have bounds to keep malformed data from producing an unbounded loop.

## What would come next?

Useful next steps are showing added/removed abilities in release comparisons, supporting attack rotations, and building an adapter for a public engine data format. Those are unfinished features, not capabilities claimed by the current version.
