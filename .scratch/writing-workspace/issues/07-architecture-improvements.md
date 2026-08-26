# 07 — Architecture improvements from the tickets 01–06 retrospective

**What to build:** A retrospective across tickets 01–06's implementation and code-review cycles found a handful of problems that repeated across multiple tickets rather than being one-off mistakes — each was caught and fixed locally every time it recurred, at the cost of a review cycle. This ticket addresses the ones with a concrete, mechanical fix, so they stop recurring rather than continuing to be caught per-ticket.

**Blocked by:** None — can start immediately

**Status:** done

- [x] `migrations/script.py.mako` is customized so newly generated Alembic revisions include `import sqlmodel` and modern (`X | Y`, `collections.abc.Sequence`) typing by default — every migration generated so far (user/session, project/document, note) needed the same by-hand fix (`import sqlmodel` missing; `Union`/`typing.Sequence` needing `ruff --fix`) because SQLModel's autogenerate output doesn't match this project's own type-syntax conventions. Also enabled the (previously commented-out) `ruff format` + `ruff check --fix` `post_write_hooks` in `alembic.ini`, so import sorting and line length are fixed automatically too — verified end-to-end by generating and discarding a scratch revision.
- [x] Frontend TypeScript types for API resources (`ProjectSummary`, `DocumentContent`, `NoteContent`, `AuthStatus`, `NoteKind`, `ContentFormat`) are generated from the backend's OpenAPI schema via `openapi-typescript`, wired as `npm run generate:api-types` (a new `writing-workspace-openapi-schema` backend script dumps `app.openapi()`) and run automatically as part of `npm run build`. `api-client.ts` now derives these six types from the generated `components["schemas"]` instead of hand-defining them.
- [x] Added `frontend/CONVENTIONS.md`, linked from `CLAUDE.md`, stating the DOM-wiring-entry-files-stay-thin rule.
- [x] Documented both SQLModel/pyright gotchas as the module docstring of `src/writing_workspace/db.py`.

## Further notes (accepted, not action items)

- The automated IDOR/broken-access-control scanner fired twice (tickets 05 and 06) on the same "no `owner_id` scoping" pattern, correctly dismissed both times: this app has exactly one `User` row by design (enforced by `bootstrap_or_reset_password`'s invariant), and the spec's Out of Scope explicitly excludes multi-user support. The reasoning is already on record in ADR-0001 and the spec — no further action needed, just noting the dismissal cost is expected to recur if automated scanning stays in the loop.
- The one real bug found this project (`create_project` doing two separate commits instead of one atomic transaction, since fixed) was not caught by any automated test — every test passed with the bug present. It was caught by a reviewer noticing the code's own docstring contradicted its behavior. There is deliberately no regression test for it, since simulating a mid-transaction crash would mean mocking internals below the project's agreed testing seam (`TestClient` against a real DB). This is a known blind spot in the current testing approach, not something this ticket proposes to fix.
- The `db.add(x); db.commit(); db.refresh(x)` triple is now repeated across five service functions (`create_project`, `create_note`, `rename_project`, `update_document`, `update_note`). Small and consistent enough to leave as-is for now; worth a `_persist(db, obj)` helper if the service layer grows further.
