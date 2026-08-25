# 01 — Project scaffolding & deployable skeleton

**What to build:** The repo goes from docs-only to a running, deployable skeleton with no domain behavior yet — prefactoring so every later ticket has tooling and a seam to land on. `uv` manages Python dependencies; `ruff` and `pyright` (strict) are configured and clean on an empty codebase; `pytest` runs. A minimal FastAPI app is served directly over HTTPS by uvicorn using a self-signed certificate. A minimal Vite + TypeScript + Vitest frontend skeleton exists, building to static assets that FastAPI serves in production; in development, the Vite dev server proxies API requests to FastAPI so there's no CORS setup needed in either mode. Alembic is wired up with an initial migration (even if the schema it creates is still empty or just a placeholder table).

**Blocked by:** None — can start immediately

**Status:** ready-for-agent

- [ ] `uv run pytest` runs (even a single trivial smoke test) against the real FastAPI app via `TestClient` over the seam agreed for backend testing
- [ ] `ruff check` and `pyright` run clean
- [ ] Frontend has a Vitest test exercising a placeholder TS module (the module-boundary seam, not the DOM)
- [ ] Visiting the app in a browser over HTTPS shows a page (even a placeholder), using the self-signed certificate
- [ ] `npm`/frontend build output is served as static assets by the FastAPI process in a production-style run
- [ ] Alembic can run a migration against the SQLite database
