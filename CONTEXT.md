# Writing Workspace

A personal tool for drafting essays and short creative pieces, where each piece of writing is developed alongside a surrounding pool of raw material — links, clippings, and stray thoughts — that hasn't yet been worked into the draft.

## Language

**Project**:
A top-level container for one piece of writing: exactly one Document plus its supporting collection of Notes.

**Document**:
The central composition being drafted within a Project — the essay or creative piece itself.
_Avoid_: Draft, piece (when ambiguous with Project)

**Note**:
A single unified entity for material that hasn't been worked into the Document yet — a saved link, something clipped from elsewhere, or the author's own thought, question, or to-do. Distinguished by its `kind`, not by separate types.
_Avoid_: Clipping, link, thought, todo (as top-level entity names — these are values of `kind`, not distinct entities)

**Kind**:
The classification of a Note: `link`, `clipping`, `thought`, `question`, or `todo`.

**Format**:
Whether a Document or Note's body is `text` or `markdown`. Only `text` is supported today; `markdown` is a planned future value on the same field.

**Session**:
A server-tracked record of a logged-in state, created at login and looked up on every authenticated request. Deliberately not a stateless token — see ADR-0001.

**Force logout**:
Revoking every active Session for the user at once, independent of individual session expiry — the response to a suspected shoulder-surfing incident.
