# Frontend conventions

## DOM-wiring entry files stay thin

`main.ts`, `editor.ts`, and `login.ts` (one per page — see [ADR-0003](../docs/adr/0003-multi-page-app-not-spa.md)) exist only to wire the DOM: element lookups, event listeners, and calls into an injectable-dependency controller module.

They must never:

- call `fetch` directly — that belongs in [`api-client.ts`](./src/api-client.ts)
- contain business logic (validation, orchestration, request/response shaping) inline

Business logic lives in a dedicated controller module with dependencies injected as constructor/factory arguments (defaulting to the real implementation), so it's testable without a DOM — see [`editor-state.ts`](./src/editor-state.ts) and [`notes-controller.ts`](./src/notes-controller.ts) for the pattern. If an entry file's event handler grows past a couple of lines of anything other than reading form fields or updating the DOM, that's the signal to extract a controller.

This was established cleanly by `editor-state.ts`, then had to be independently rediscovered by code review when `editor.ts`'s Notes UI reverted to ~90 lines of untested inline CRUD orchestration before `notes-controller.ts` was extracted. Writing it down here is meant to stop that rediscovery from recurring.
