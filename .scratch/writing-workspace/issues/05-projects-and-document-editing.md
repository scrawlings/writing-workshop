# 05 — Projects and Document editing

**What to build:** An authenticated author sees a list of their Projects. They can create a new Project, which automatically creates its attendant empty Document in the same step (a Project is never observed without its Document). They can rename and delete a Project from the list. Opening a Project navigates (full page load, per ADR-0003 — no client router) to an editor page where the Document's text is edited in a CodeMirror 6 editor and saved.

**Blocked by:** 02 — Login, logout, and session validation

**Status:** ready-for-agent

- [ ] The Project list is only reachable with a valid session; unauthenticated requests are rejected
- [ ] Creating a Project creates both the `Project` row and its `Document` row (with `format` defaulting to `text`) in one step
- [ ] The Project list shows all of the author's Projects and reflects renames and deletions
- [ ] Renaming a Project updates its title as shown in the list
- [ ] Deleting a Project removes it (and its Document) from the list
- [ ] Opening a Project navigates to a distinct editor page (full page load) showing that Project's Document
- [ ] Editing the Document's text in the CodeMirror editor and saving persists the new text
- [ ] Reloading the editor page shows the most recently saved Document text
