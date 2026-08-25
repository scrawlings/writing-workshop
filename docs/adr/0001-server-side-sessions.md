# Server-side sessions instead of stateless tokens

This is a single-user app, so a stateless signed cookie (or JWT) would normally be the simpler choice — no session store, no per-request lookup. We chose server-tracked sessions instead (a `sessions` table, looked up on every authenticated request), because the user needs "force logout": the ability to instantly invalidate every active login if they suspect someone saw their screen or credentials. A stateless token can't be revoked before it expires; a server-side session record can be deleted immediately. Password changes also revoke all other sessions as a matter of course, since a shoulder-surfed password implies a possibly-compromised session too.

## Considered Options

- Stateless signed cookie / JWT — rejected: no way to revoke a single token before its expiry without a separate blocklist, which is just a session store by another name.
