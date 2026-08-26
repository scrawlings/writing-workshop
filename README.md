# Writing Workspace — Tutorial

A personal, single-user web app for drafting essays and short creative pieces. Each **Project** centers on one **Document** (the piece itself) surrounded by a collection of **Notes** — links, clippings, thoughts, questions, and to-dos that haven't been worked into the draft yet. See [`CONTEXT.md`](./CONTEXT.md) for the full domain glossary and [`.scratch/writing-workspace/spec.md`](./.scratch/writing-workspace/spec.md) for the original spec.

This document covers building, running, and using the app, and gives a tour of the technology at each layer with pointers into the code.

## Prerequisites

- **Python 3.14+** and **[uv](https://docs.astral.sh/uv/)** — uv manages the Python venv, dependency lockfile, and provides `uv run`.
- **Node.js + npm** — for the frontend build.
- **`openssl`** on your `PATH` — used once to generate a local self-signed TLS certificate (present by default on macOS/Linux).

## Building the app

The backend and frontend are built independently.

### Backend

```sh
uv sync
```

`uv sync` reads [`pyproject.toml`](./pyproject.toml) / [`uv.lock`](./uv.lock) and creates `.venv/` with exact pinned versions. There's no separate "build" step for the backend — it's interpreted, so `uv sync` is the whole build. Static checks:

```sh
uv run ruff check .    # lint — see [tool.ruff] in pyproject.toml
uv run pyright         # type check, strict mode — see [tool.pyright]
```

### Frontend

```sh
cd frontend
npm install
npm run build
```

`npm run build` first runs `generate:api-types` — which shells out to `uv run` to dump the backend's OpenAPI schema, then feeds it to [`openapi-typescript`](https://openapi-ts.dev/) to (re)generate `frontend/src/api-types.generated.ts` (gitignored) — so a backend `uv sync` is a prerequisite even for a frontend-only build. It then runs `tsc` (typecheck only — [`frontend/tsconfig.json`](./frontend/tsconfig.json) has `noEmit: true`) and `vite build`, which bundles three separate entry points (multi-page app, see [ADR-0003](./docs/adr/0003-multi-page-app-not-spa.md)) into `frontend/dist/`. See the `input` map in [`frontend/vite.config.ts`](./frontend/vite.config.ts). Run `npm run generate:api-types` on its own to refresh types during `npm run dev` without a full build.

### Database schema

The schema is managed by [Alembic](https://alembic.sqlalchemy.org/) migrations under [`migrations/versions/`](./migrations/versions/). Apply them to create/update `writing_workspace.db`:

```sh
uv run alembic upgrade head
```

### Configuration

Runtime settings ([`src/writing_workspace/settings.py`](./src/writing_workspace/settings.py), via [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)) default to the values below, and are overridable with `WRITING_WORKSPACE_*` environment variables or a `.env` file at the repo root (gitignored):

| Setting                | Env var                                  | Default                    |
| ----------------------- | ----------------------------------------- | --------------------------- |
| `db_path`                | `WRITING_WORKSPACE_DB_PATH`                | `writing_workspace.db`      |
| `certs_dir`              | `WRITING_WORKSPACE_CERTS_DIR`              | `certs/`                    |
| `host`                   | `WRITING_WORKSPACE_HOST`                   | `0.0.0.0`                   |
| `port`                   | `WRITING_WORKSPACE_PORT`                   | `8443`                      |
| `session_lifetime_days`  | `WRITING_WORKSPACE_SESSION_LIFETIME_DAYS`  | `30`                        |

## Running the app

### 1. Create the first user

There's no signup page — the only account is created via the break-glass CLI script ([`src/writing_workspace/reset_password.py`](./src/writing_workspace/reset_password.py), see [ticket 04](./.scratch/writing-workspace/issues/04-break-glass-password-reset.md)):

```sh
uv run writing-workspace-reset-password
```

Run with no `User` row present, it prompts for a username and password and creates the account. Run again later, it resets the existing account's password and revokes every session — this is also your recovery path if you forget your password (there's no email-based reset).

### 2. Start the server

```sh
uv run writing-workspace-serve
```

This builds and serves everything from one FastAPI process on `https://0.0.0.0:8443` by default (see [Configuration](#configuration) to change the host/port):

- API routes under `/api/...`
- The built frontend (`frontend/dist/`) served as static files, mounted at `/` in [`src/writing_workspace/app.py`](./src/writing_workspace/app.py)

On first run, [`dev_certificate.py`](./src/writing_workspace/dev_certificate.py) generates a self-signed TLS certificate into `certs/` (gitignored) via `openssl`, and uvicorn terminates TLS directly with it — no reverse proxy (see [ADR-0001](./docs/adr/0001-server-side-sessions.md) for why this app self-hosts rather than using a managed auth/TLS provider). Your browser will warn about the untrusted certificate on first visit; that's expected for a self-hosted personal tool.

Open `https://<host>:8443/` and log in.

### Frontend dev mode (optional, for iterating on the UI)

Instead of rebuilding the bundle on every change, run the Vite dev server alongside the backend:

```sh
uv run writing-workspace-serve   # terminal 1 — API on :8443
cd frontend && npm run dev       # terminal 2 — Vite dev server, default :5173
```

Vite's dev server proxies `/api/*` to `https://127.0.0.1:8443` (see the `server.proxy` block in `vite.config.ts`), so the frontend talks to the real backend with hot module reload and no CORS setup needed in either mode.

## Using the app

1. **Log in** at `/login.html` with the account you created above. A session cookie is issued and you land on the project list.
2. **Projects list** (`/`, wired in [`frontend/src/main.ts`](./frontend/src/main.ts)) — create a project by title (this also creates its empty Document in one step), rename or delete existing ones.
3. **Open a project** — a full page navigation (no client router, per ADR-0003) to `/editor.html?project=<id>`.
4. **Edit the Document** — a [CodeMirror 6](https://codemirror.net/) editor pre-loaded with the saved text ([`frontend/src/editor.ts`](./frontend/src/editor.ts)); click **Save** to persist.
5. **Notes** — below the Document, add a Note by picking a `kind` (`link`, `clipping`, `thought`, `question`, `todo`) and body text. Only `link`-kind Notes show a source-URL field. Notes render grouped by kind ([`frontend/src/note-grouping.ts`](./frontend/src/note-grouping.ts)); edit or delete any Note inline.
6. **Account actions** — password change (`POST /api/auth/change-password`) requires the current password and logs every session out, including the one that made the request; **force logout** (`POST /api/auth/force-logout`) kills every session without touching the password — use it if you suspect someone saw your screen. Neither has UI yet (ticket 03 was API-only); call them directly if needed.
7. **Log out** ends the current session only.

## Architecture tour

### Server framework

**[FastAPI](https://fastapi.tiangolo.com/)** on **[Uvicorn](https://www.uvicorn.dev/)**. The app factory is [`src/writing_workspace/app.py`](./src/writing_workspace/app.py); it composes three routers:

- [`auth/router.py`](./src/writing_workspace/auth/router.py) — login, logout, session check, password change, force logout
- [`projects/router.py`](./src/writing_workspace/projects/router.py) — Projects, Documents, Notes, gated as a whole via `dependencies=[Depends(require_session)]`
- the top-level `/api/health` route in `app.py`

Request/response shapes are [Pydantic](https://docs.pydantic.dev/) models defined alongside each router.

### Persistence

**[SQLite](https://sqlite.org/)** via **[SQLModel](https://sqlmodel.tiangolo.com/)** (SQLAlchemy + Pydantic combined — see [ADR-0002](./docs/adr/0002-sqlmodel-over-raw-sql.md) for why this was chosen over hand-written SQL) and **[Alembic](https://alembic.sqlalchemy.org/)** for migrations. The engine and per-request session dependency live in [`src/writing_workspace/db.py`](./src/writing_workspace/db.py); domain tables are `User`/`Session` ([`auth/models.py`](./src/writing_workspace/auth/models.py)) and `Project`/`Document`/`Note` ([`projects/models.py`](./src/writing_workspace/projects/models.py)).

### Security

- **Password hashing**: [argon2-cffi](https://argon2-cffi.readthedocs.io/) (`hash_password`/`verify_password` in [`auth/service.py`](./src/writing_workspace/auth/service.py)).
- **Sessions**: server-tracked, not stateless JWTs/signed cookies — see [ADR-0001](./docs/adr/0001-server-side-sessions.md) for why (it's what makes "force logout" possible: a stateless token can't be revoked before it expires). An opaque random token (`secrets.token_urlsafe`) is hashed (SHA-256) before storage; the raw token only ever lives in the cookie. Sessions live 30 days (`SESSION_LIFETIME` in `auth/service.py`) unless revoked sooner.
- **Cookie flags**: `httponly`, `secure`, `samesite=strict` (`_set_session_cookie` in [`auth/router.py`](./src/writing_workspace/auth/router.py)).
- **TLS**: self-signed, terminated directly by uvicorn (see [`dev_certificate.py`](./src/writing_workspace/dev_certificate.py)) — appropriate for a self-hosted single-user app on a home network, not for a public multi-tenant service.
- **Recovery**: [`reset_password.py`](./src/writing_workspace/reset_password.py) is a CLI-only path, never an HTTP route, by design.

### Frontend

**[Vite](https://vite.dev/)** + **TypeScript** + **[Vitest](https://vitest.dev/)**, multi-page (not a SPA — [ADR-0003](./docs/adr/0003-multi-page-app-not-spa.md)): `index.html`, `login.html`, `editor.html`, each with its own entry script. No UI framework — plain DOM APIs. Two kinds of module:

- **Tested logic**, kept free of DOM code: [`api-client.ts`](./frontend/src/api-client.ts) (all `fetch` calls), [`auth-guard.ts`](./frontend/src/auth-guard.ts) (login-redirect logic), [`editor-state.ts`](./frontend/src/editor-state.ts) and [`notes-controller.ts`](./frontend/src/notes-controller.ts) (save/CRUD orchestration, dependencies injected for testability), [`note-grouping.ts`](./frontend/src/note-grouping.ts) (pure grouping logic).
- **Untested DOM wiring**: `main.ts`, `login.ts`, `editor.ts` — element lookups, event listeners, calls into the modules above. See [`frontend/CONVENTIONS.md`](./frontend/CONVENTIONS.md) for the rule this split follows.

Document editing uses **[CodeMirror 6](https://codemirror.net/)**'s `basicSetup` bundle.

API resource types (`ProjectSummary`, `DocumentContent`, `NoteContent`, `AuthStatus`, `NoteKind`, `ContentFormat`) are generated from the backend's OpenAPI schema rather than hand-written — see `generate:api-types` above and [`api-client.ts`](./frontend/src/api-client.ts).

## Testing

```sh
uv run pytest -q                       # backend — FastAPI TestClient against a real temp SQLite DB
cd frontend && npx vitest run          # frontend — Vitest against the tested modules above, fetch mocked at the edge
```

Both seams are documented in the spec's [Testing Decisions](./.scratch/writing-workspace/spec.md#testing-decisions) section. There's no browser/e2e automation in the committed suite by design (same section) — UI changes are verified manually or with a scratch Playwright install, never committed as a dependency.

## Further reading

- [`CONTEXT.md`](./CONTEXT.md) — domain glossary (Project, Document, Note, Kind, Format, Session, Force logout)
- [`docs/adr/`](./docs/adr/) — architecture decisions and why
- [`.scratch/writing-workspace/spec.md`](./.scratch/writing-workspace/spec.md) — full v1 spec, user stories, and what's explicitly out of scope
- [`.scratch/writing-workspace/issues/`](./.scratch/writing-workspace/issues/) — the implementation tickets, each with acceptance criteria
