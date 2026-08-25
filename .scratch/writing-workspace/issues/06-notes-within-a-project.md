# 06 — Notes within a Project

**What to build:** Within a Project's editor page, the author can create, edit, and delete Notes alongside the Document. Each Note is tagged with a `kind` (`link`, `clipping`, `thought`, `question`, or `todo`); `link`-kind Notes may optionally carry a `source_url`. Notes are visibly grouped or otherwise distinguishable by `kind` in the editor page so the author can scan for, e.g., all open questions at a glance.

**Blocked by:** 05 — Projects and Document editing

**Status:** ready-for-agent

- [ ] Creating a Note within a Project requires selecting a `kind` and persists it with `format` defaulting to `text`
- [ ] A `link`-kind Note can optionally be given a `source_url`; other kinds do not expose that field
- [ ] Editing a Note's text persists the change
- [ ] Deleting a Note removes it from the Project's Notes
- [ ] The editor page displays a Project's Notes grouped or otherwise clearly distinguishable by `kind`
- [ ] Notes are scoped to their Project — Notes from one Project never appear under another
- [ ] The Notes area is only reachable with a valid session, same as the rest of the editor page
