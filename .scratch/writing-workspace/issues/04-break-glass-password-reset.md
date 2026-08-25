# 04 — Break-glass password reset script

**What to build:** A server-side CLI script, run directly on the host (not reachable over HTTP), that overwrites the single User's password hash and revokes every active `Session` row. This is the recovery path for a forgotten password, given there's no email-based reset flow.

**Blocked by:** 02 — Login, logout, and session validation

**Status:** done

- [x] Running the script with a new password updates the stored password hash so the new password authenticates successfully
- [x] Running the script revokes every existing `Session` row for the user
- [x] The script is not exposed as an HTTP endpoint — it only runs via direct host/CLI access
- [x] Logging in with the old password fails after the script has run
