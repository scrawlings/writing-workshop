# 03 — Password change and force logout

**What to build:** An authenticated user can change their password by supplying the current password and a new one; on success every active session is revoked — including the one that made the request — so the user must log back in with the new password. A separate "force logout" action revokes every active session for the user without touching the password, for use when the author suspects someone saw their screen or credentials.

**Blocked by:** 02 — Login, logout, and session validation

**Status:** ready-for-agent

- [ ] Changing the password without providing the correct current password is rejected and the password is unchanged
- [ ] Changing the password with the correct current password updates the stored password hash
- [ ] A successful password change revokes every `Session` row for the user, including the session that made the request — the next request with the old cookie is rejected
- [ ] After a password change, logging in requires the new password (the old one no longer works)
- [ ] Force logout revokes every `Session` row for the user without changing the password hash
- [ ] After force logout, every previously valid session cookie is rejected on the next request
- [ ] Force logout does not require the current password (it's reachable from within an already-authenticated session)
