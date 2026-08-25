# 02 — Login, logout, and session validation

**What to build:** The seeded single User can log in through a login page with a username and password, receiving a session cookie (`httponly`, `secure`, `samesite=strict`) backed by a `Session` row in the database (opaque token, created-at, expires-at, revoked-at). Any authenticated route only serves a request whose session token maps to a `Session` row that is neither expired nor revoked; unauthenticated requests are rejected. The frontend calls a session-check endpoint on load and redirects to the login page when the session is invalid. Logout revokes the current session only.

**Blocked by:** 01 — Project scaffolding & deployable skeleton

**Status:** ready-for-agent

- [ ] Logging in with the correct username/password issues a session cookie and creates a `Session` row
- [ ] Logging in with an incorrect password is rejected and no session is created
- [ ] A request to an authenticated route without a valid session cookie is rejected
- [ ] A request to an authenticated route with a valid, unexpired, unrevoked session succeeds
- [ ] The session-check endpoint returns invalid for a missing/expired/revoked session and valid otherwise; the frontend redirects to login on invalid
- [ ] Logout revokes the current session's `Session` row; the same cookie no longer authenticates afterward
- [ ] Logout does not affect other active sessions (verified once ticket 03 exists, but the revoke-only-current behavior should already be scoped correctly here)
