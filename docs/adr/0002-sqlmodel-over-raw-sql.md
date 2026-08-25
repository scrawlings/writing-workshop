# Use SQLModel instead of hand-written SQL

The default lean for this project is minimal, single-purpose libraries, and at this app's scale (single user, half a dozen tables) hand-written SQL over the stdlib `sqlite3` module would have been the leaner choice. We chose SQLModel instead, deliberately trading that minimalism for two things: it's a widely-used tool worth learning, and it still returns typed query results in Python, which fits the project's broader "lean into typing" goal.

## Considered Options

- Hand-written SQL over `sqlite3`/`aiosqlite` — rejected: no learning value for this project's goals, even though it remains the leaner runtime choice.
