Status: ready-for-agent

# Writing Workspace — v1

## Problem Statement

The author writes essays and small creative pieces, but the raw material for a piece — links, things clipped from the internet, stray thoughts, questions, to-dos — accumulates separately from the piece itself and gets lost or forgotten before it's worked into the draft. There's no single private place, reachable from both desktop and mobile, where a piece of writing and its surrounding material live together.

## Solution

A personal, single-user web app. The author keeps a list of Projects; each Project centers on one Document (the composition being drafted) surrounded by a collection of Notes (links, clippings, thoughts, questions, to-dos) that haven't yet been worked into the Document. The author logs in securely over HTTPS from any device on the home network, including mobile, and edits both the Document and its Notes directly in the browser.

## User Stories

1. As the author, I want to see a list of all my Projects, so that I can pick up any piece of writing I'm working on.
2. As the author, I want to create a new Project, so that I can start a new essay or creative piece.
3. As the author, I want each new Project to come with an empty Document already attached, so that I don't have to perform a separate "create document" step.
4. As the author, I want to rename a Project, so that its title reflects what the piece has become as it develops.
5. As the author, I want to delete a Project, so that I can remove pieces I've abandoned or already exported elsewhere.
6. As the author, I want to open a Project and see its Document and its Notes together, so that I can draw on the surrounding material while I write.
7. As the author, I want to edit the Document's text directly in the browser, so that I can draft and revise without leaving the app.
8. As the author, I want my edits to the Document to be saved reliably, so that I don't lose work if I close the tab or my phone locks.
9. As the author, I want to add a new Note to a Project, so that I can capture material before it's lost.
10. As the author, I want to tag a Note as a `link`, so that I can save a URL worth returning to.
11. As the author, I want to tag a Note as a `clipping`, so that I can paste in text cut from somewhere else.
12. As the author, I want to tag a Note as a `thought`, so that I can jot down an idea before it slips away.
13. As the author, I want to tag a Note as a `question`, so that I can record something I need to resolve before the piece is finished.
14. As the author, I want to tag a Note as a `todo`, so that I can track a concrete task the piece still needs.
15. As the author, I want a `link`-kind Note to optionally carry a source URL, so that I can get back to where the material came from.
16. As the author, I want to edit an existing Note's text, so that I can refine a thought as it develops.
17. As the author, I want to delete a Note, so that I can clear out material that's been worked into the Document or is no longer useful.
18. As the author, I want to see my Notes grouped or distinguishable by `kind`, so that I can scan for, say, all my open questions at a glance.
19. As the author, I want to log in with a username and password before I can see or edit anything, so that my drafts stay private.
20. As the author, I want the connection to be HTTPS even though the certificate is self-signed, so that traffic between my devices and the server is encrypted.
21. As the author, I want the app to check on load whether my session is still valid, so that I'm sent to the login screen instead of seeing a broken app if I've been logged out.
22. As the author, I want to stay logged in across page reloads and app restarts (until the session expires or I explicitly log out), so that I'm not re-entering my password constantly on mobile.
23. As the author, I want to change my password from within the app, so that I can rotate it periodically or after a concern.
24. As the author, I want changing my password to require my current password, so that a session left open on an unlocked device can't be used to lock me out by changing the password to something unknown to me.
25. As the author, I want changing my password to end every active session, including the one I used to change it, so that I have to log back in with the new password and know it took effect everywhere.
26. As the author, I want a "force logout" action that ends every active session immediately, so that if I suspect someone saw my screen or credentials, I can cut off access from every device at once without necessarily changing my password.
27. As the author, if I forget my password and get locked out, I want a way to reset it using direct access to the server, so that I'm not permanently locked out with no email-based recovery available.
28. As the author, I want to use the app comfortably from a mobile browser, so that I can capture a Note or read the Document while away from my desk.
29. As the author, I want the Document and each Note to be stored with a format marker (currently always "text"), so that the app can add markdown support later without a data migration.
30. As the author, I want no one but me to be able to sign up or create an account, so that the app never grows a public registration surface.

## Implementation Decisions

**Domain model** (see `CONTEXT.md`): `Project` has exactly one `Document` and a collection of `Note`s. `Note` is a single entity distinguished by `kind` (`link` | `clipping` | `thought` | `question` | `todo`), with an optional `source_url` (relevant chiefly to `link`). `Document` and `Note` both carry a `format` field (`text` | `markdown`), defaulting to and, for this spec, always `text` — the field exists now so a future markdown rollout is additive, not a migration.

**Modules**:
- **Auth module**: owns `User` (single row) and `Session` records, password hashing (argon2), session-cookie issuance/validation, and the login / logout / force-logout / change-password / session-check operations. This is a stateful session store, not a stateless token — see ADR-0001; a signed cookie carries an opaque token that's looked up against the `Session` table on every request.
- **Projects module**: CRUD over `Project`, and creation of a Project's attendant `Document` as a single transactional step (a Project is never observed without its Document).
- **Notes module**: CRUD over `Note`, scoped to a parent `Project`.
- **Data access**: SQLModel (sync) against SQLite, per ADR-0002. Schema managed by Alembic migrations.
- **Frontend**: a multi-page TypeScript app (no client-side router — ADR-0003) built with Vite: a login page, a project-list page, and a project-editor page (Document + Notes together). The editor's text areas use CodeMirror 6. All pages talk to the backend through a single JSON API client module.
- **Serving**: one FastAPI process serves both the JSON API and the built frontend static assets; uvicorn terminates TLS directly using a self-signed certificate. In development, the Vite dev server proxies API requests to FastAPI.

**Session/auth contract**:
- Session cookie: `httponly`, `secure`, `samesite=strict`, holding an opaque random token.
- `Session` record: token (or its hash), owning user, created-at, expires-at, revoked-at (nullable).
- A request is authenticated only if its token maps to a `Session` row that is neither expired nor revoked.
- Login issues a new `Session` row and sets the cookie.
- Logout revokes only the current session.
- Force-logout revokes every `Session` row for the user.
- Change-password (after verifying the current password) updates the password hash and revokes every `Session` row for the user, including the one making the request — the caller must log in again afterward.
- Break-glass recovery is a server-side script, run directly on the host, that overwrites the password hash and revokes all sessions. It is not reachable over HTTP.

**API shape** (JSON, prefixed distinctly from the served frontend assets):
- Auth: login, logout, force-logout, change-password, session-check.
- Projects: list, create, rename, delete.
- Documents: read and update the single Document belonging to a Project.
- Notes: list (scoped to a Project), create, update, delete.

**Schema** (conceptual, not final column-level DDL):
- `User`: id, username, password_hash.
- `Session`: id/token, user_id, created_at, expires_at, revoked_at.
- `Project`: id, title, created_at, updated_at.
- `Document`: id, project_id (one-to-one), body, format, updated_at.
- `Note`: id, project_id, kind, source_url (nullable), body, format, created_at, updated_at.

## Testing Decisions

Tests exercise external behavior at the two seams agreed for this spec — no mocking of internals within a seam, and no seam finer-grained than these two:

- **Backend seam**: FastAPI's `TestClient` (httpx) against the real app, backed by a real SQLite database (schema created fresh per test run). Tests send real HTTP requests and assert on real HTTP responses and persisted state — covering routing, session auth, and SQLModel persistence as one behavior. This includes: login/logout/force-logout/change-password flows and their effect on session validity; Project/Document/Note CRUD and their authorization boundary (no unauthenticated access); the one-Document-per-Project invariant.
- **Frontend seam**: Vitest against the TypeScript modules directly — the API client module and the editor-state controller — asserting on their public function signatures (inputs and outputs). The only thing mocked is the true edge of the module boundary (`fetch`); nothing inside the module under test is mocked.
- No browser or end-to-end automation in this spec — out of scope per the agreed seams.

## Out of Scope

- Markdown rendering or editing (the `format` field exists and defaults to `text`; no `markdown` behavior is built).
- The export/migration-to-single-document feature — deferred by the author as easy to add later.
- Any UI for viewing or managing individual active sessions/devices.
- Email-based or self-service password reset.
- Multi-user support, roles, or permissions beyond the single author account.
- Search across Documents or Notes.
- File or image attachments on Notes.
- Browser/end-to-end test automation.

## Further Notes

- Deployment target is a single home-LAN server; see ADR-0001 (server-side sessions), ADR-0002 (SQLModel over raw SQL), and ADR-0003 (multi-page app over a client router) for the reasoning behind decisions that depart from the obvious default.
- Domain vocabulary throughout this spec follows `CONTEXT.md`; implementers should keep using those terms (`Project`, `Document`, `Note`, `Kind`, `Format`, `Session`, `Force logout`) rather than drifting to synonyms.
