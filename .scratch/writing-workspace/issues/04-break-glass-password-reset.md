# 04 — Break-glass password reset script

**What to build:** A server-side CLI script, run directly on the host (not reachable over HTTP), that overwrites the single User's password hash and revokes every active `Session` row. This is the recovery path for a forgotten password, given there's no email-based reset flow. The same script is also the only way to create the very first User — the app has no signup flow, so if no User row exists yet, the script creates one instead of resetting.

**Blocked by:** 02 — Login, logout, and session validation

**Status:** done

- [x] Running the script with a new password updates the stored password hash so the new password authenticates successfully
- [x] Running the script revokes every existing `Session` row for the user
- [x] The script is not exposed as an HTTP endpoint — it only runs via direct host/CLI access
- [x] Logging in with the old password fails after the script has run
- [x] Running the script when no User row exists yet prompts for a username and creates the first User with the given password, instead of erroring
- [x] Running the script when a User already exists ignores any username input and resets that user's password, as before
- [x] After bootstrap, logging in with the newly created username and password succeeds
