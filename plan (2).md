# CricketStats Pro — RBAC Bug Audit & Fix Plan

> **Audience**: the implementing coding agent (Antigravity) and the project owner.
> **Audited source**: `CONSTRAINTS_IMPLEMENTATION.md` (referred to as **CI**, line numbers = `CI:Lnnn`).
> **Original source paths** (from CI): `app.py`, `rbac.py`, `migrations.py`, `manage.py`, and the frontend JS files (`auth.js`, `profile.js`, `admin.js`, `teams.js`, `players.js`, `roster.js`, `series.js`, `inbox.js`, `shell.js`, `events.js`, `register-manager.js`).

---

## 0. Scope, limits, and rules for the implementing agent

1. **Only the CI document was audited**, not the real `.py`/`.js` files. Every bug below is proven from the code shown in CI. Items marked **[VERIFY]** depend on code that CI does not show. Open the real file, confirm the bug exists, then patch. Do not patch blindly.
2. Table and column names in the fixes follow CI (`Squad`, `SeriesSquadPlayers`, `SeriesTeams`, `SquadSubmission`, `Players`, `Team`). CI is inconsistent about squad table names (`Squad`, `SeriesSquadPlayers`, `SeriesSquads` at CI:L652). **Check `migrations.py` for the real names first.**
3. Work in the phase order of section 5. Run the tests of section 6 after every phase.
4. Never trust role, team, or ownership from the request. Derive them from `g.user` (DB session row) and enforce them **inside the SQL `WHERE` clause**, not only in Python `if` statements.
5. Every write handler must (a) run in one `BEGIN IMMEDIATE` transaction, (b) call `record_change(...)`, (c) return a precise 4xx instead of a 500.

---

## 1. Constraint scorecard

| Constraint | Status | Why | Bugs |
|---|---|---|---|
| Fan: register / sign in | Partial | Works, but hashing method is not what CI claims, validation is thin | B14, B15 |
| Fan: profile + DP | Partial | Email update can 500, no explicit field rejection | B12, B14, B27 |
| Fan: global read-only | **Fail** | Mutating routes are `public=True`; `single_player_ops` never rejects a fan | B01, B02 |
| Admin: auth + profile | Pass* | *Admin CLI not shown* **[VERIFY]** | — |
| Admin: branding | Partial | Accepts empty name, logo route unverified | B24 |
| Admin: managers (1 per team) | **Fail** | Expired invites block a team forever, UTC/local mismatch, delete-manager hits FK error, races | B05, B10, B11, B12, B13 |
| Admin: players/teams CRUD | Partial | Reassign never validates, lock guard compares wrong case, team delete hits FK | B08, B18, B19 |
| Admin: tournaments + lifecycle | **Fail** | Transition guards incomplete, case bug, no change-log | B06, B08, B09 |
| Admin: automated dispatch | Partial | New managers never receive requests for existing series, no live push | B06, B17 |
| Manager: register via invite | Partial | Non-atomic token use, 500 on conflicts | B12, B13 |
| Manager: own-team players only | **Fail** | Scope checked in Python outside the write; PUT may move players; fan not blocked | B02, B16 |
| Manager: read-only teams | Pass | Admin-only gating present (but via `public=True`, see B01) | B01 |
| Manager: own-team squads | **Fail** | Final submit stores no players, no team/enrolment/series-status check, legacy route bypasses rules | B03, B04 |
| Manager: inbox | Pass | Scoped by `recipientID` | B06 (live push) |
| System: instant sync | **Fail** | Only branding calls `record_change` | B06, B07 |
| System: visibility rules | **Fail** | Legacy squad GET and `/api/changes` leak draft data | B04, B07 |
| System: RBAC at route + DB level | **Fail** | Deny-by-default is defeated by `public=True`; DB-level scoping missing | B01, B02, B13, B16 |

---

## 2. Bug register

Severity: **C** critical (breaks a stated constraint or security), **H** high, **M** medium.

### Critical

**B01 (C) — Mutating routes are registered `public=True` and "gated in the view".**
- Where: `POST/PUT/DELETE /api/teams` and `/api/teams/<name>` (CI:L626-629, L481-488); `POST/PUT/DELETE /api/players[/<pid>]` (CI:L637-640, L455-457); `POST/PUT/DELETE /api/series[/<id>]` (CI:L649-652); `POST /api/series/<id>/teams/<name>/squad` (CI:L661).
- Problem: `access(public=True)` returns `f(...)` immediately (CI:L253-254). The "deny-by-default" check (CI:L565-573) only tests that *a* policy exists, and `public=True` is a policy. So the whole RBAC layer is bypassed on every write route, and each view must remember to re-check. One forgotten `if` is a privilege escalation. The `status != 'active'` check is also skipped on these routes.
- Fix: split each route into one function per HTTP method with its own `@access(...)`, and add the startup assertion in section 4.1.

**B02 (C) — A fan can pass `single_player_ops` for PUT/DELETE.**
- Where: CI:L455-475. `is_admin` is computed but never used; only the `is_manager` branch can return 403. A user with role `fan` has a user object (passes `if not user`), is neither manager nor admin, and falls through to the mutation.
- Fix: replace with `@access('admin','manager')` routes plus SQL-scoped writes (section 4.5).

**B03 (C) — `submit_own_squad_final` never stores the squad and trusts the client.**
- Where: CI:L494-516. The only write is `INSERT OR REPLACE INTO SquadSubmission`. The player IDs are only counted (`len(player_ids) < 11`), never saved, never validated. Missing checks:
  - duplicates (`[5]*11` passes),
  - non-integer values,
  - players that belong to **another team** (cross-team tampering),
  - team enrolled in this series,
  - series status is `upcoming`,
  - series exists (a missing series fails with an uncaught FK error, 500).
- Also `INSERT OR REPLACE` deletes and re-inserts the row, and the lock check (SELECT) and write are not atomic.
- Fix: one shared `save_squad()` service (section 4.4) plus DB triggers.

**B04 (C) — Duplicate legacy squad route bypasses the squad rules and leaks drafts.**
- Where: `GET/POST /api/series/<id>/teams/<name>/squad` is `public=True` (CI:L660-661) and the frontend still calls it from `handleSaveSquad`.
  - `POST`: the matrix lists only "409 if already locked". There is no "min 11" rule, so a manager can finalize with 1 player. Admin can also write any team's squad, which the constraints do not grant (constraints give squad operations only to the Manager).
  - `GET`: returns the full roster, selected IDs and lock flag to anyone, including unauthenticated visitors, so draft squads leak. S2 filtering (CI:L554-558) is only applied in `single_series`.
- Fix: delete the legacy write path, route both `own` endpoints through `save_squad()`, and apply `can_view_squad()` to every squad read.

**B05 (C) — Deleting a manager always fails with a foreign-key error.**
- Where: `DELETE /api/admin/managers/<id>` (CI:L617). `invitations.usedBy REFERENCES users(id)` (CI:L115) has no `ON DELETE` action, and every invited manager has an invitation row pointing at them. Same for `SquadSubmission.submittedBy` (CI:L130), `users.createdBy` (CI:L81), `notifications.senderID` (CI:L155). With `PRAGMA foreign_keys=ON` this raises `IntegrityError` → 500. The Admin "remove managers" constraint cannot be met.
- Fix: null the references in the handler now (section 4.7); optionally rebuild the tables with `ON DELETE SET NULL` in a migration.

**B06 (C) — Most state changes never call `record_change()`.**
- Where: only `update_branding_settings` calls it (CI:L292). None of these do: `register`, `me_profile`, `invite_manager`, `register_manager`, `reassign_player`, `update_series_status` (only `record_audit`, CI:L391), series-create dispatch (CI:L399-412), `submit_own_squad_final`. System constraint "instantly propagate to all sessions" is therefore false for almost everything.
- Fix: coverage table in section 4.6.

**B07 (C) — Event endpoints leak data and are not role-gated.**
- Where: `GET /api/changes` and `GET /api/events` are `public=True` (CI:L679-680); `POST /api/events/ticket` is `public=True` but needs a Bearer token (CI:L678). `/api/changes?since=0` returns the whole `change_log` including `scopeTeam`/`scopeUserID` to unauthenticated callers.
- Fix: `@access('fan','manager','admin')` on all three, filter by scope for the caller, and close the stream when the user is revoked (section 4.6).

### High

**B08 (H) — Series status case mismatch makes guards silently not fire.**
- Where: raw SQL uses `s.status IN ('upcoming','running')` (CI:L345), but the API says series are created with status `Upcoming` (CI:L649) and the code needs `normalize_series_status()` before comparing (CI:L362, L369). SQLite string comparison is case-sensitive, so if any row is stored as `Upcoming`, the "player locked in finalized squad" guard in `reassign_player` never triggers.
- Fix: migration normalizing all values to lowercase, triggers enforcing the enum, and `LOWER(...)` in any remaining query (section 4.2).

**B09 (H) — Lifecycle guards are incomplete.**
- Where: CI:L369-390. Only `finished → other` and `upcoming → running` are guarded. So:
  - `upcoming → finished` skips the "all squads final" rule,
  - `running → upcoming` is allowed,
  - a series with zero or one team can be started (the `missing` query returns nothing),
  - an unknown or missing `status` value depends on `normalize_series_status` behaviour (unverified).
- Fix: explicit transition map + minimum-teams rule (section 4.3).

**B10 (H) — Invitation expiry uses two different clocks.**
- Where: invitation `expiresAt` is written with Python `datetime.now()` (local time, CI:L320) but compared with SQLite `datetime('now')` (UTC, CI:L434). On a server in UTC+5 an invite lives 5 hours longer than intended; on UTC-x it can be born expired. Same risk wherever `sessions.expiresAt` is written in Python.
- Fix: write expiry in SQL (`datetime('now','+3 days')`) so both sides use the same clock.

**B11 (H) — An expired invitation blocks the team forever.**
- Where: `uq_one_open_invite_per_team` (CI:L120-121) and the open-invite check (CI:L314) treat an invite as open while `usedAt IS NULL AND revokedAt IS NULL`, ignoring `expiresAt`. After 3 days the admin cannot invite a manager for that team (409) until the invite is manually revoked.
- Fix: auto-revoke stale invites inside `invite_manager` before the checks (section 4.7).

**B12 (H) — Unhandled `sqlite3.IntegrityError` → HTTP 500.**
- Where: `invite_manager` (unknown team → FK error; email already in `users`), `register_manager` (email already exists, team got a manager meanwhile; CI:L441-444), `me_profile` (duplicate email, CI:L236), `reassign_player` (bad team), `submit_own_squad_final` (bad series), team delete (CI:L629).
- Fix: validate existence up front and add a global `IntegrityError` handler that returns 409 (section 4.1) as a safety net.

**B13 (H) — Check-then-act is not atomic.**
- Where: `invite_manager` (CI:L309-325), `register_manager` token check then use (CI:L432-446), `submit_own_squad_final` (CI:L505-514), `reassign_player` (CI:L340-350). Python's `sqlite3` opens a transaction only at the first `INSERT/UPDATE/DELETE`, so the guard `SELECT`s run outside the write transaction. Two concurrent requests can both pass the guard. The partial unique indexes turn the loser into a 500, not a clean 409. Also, one invitation token could be redeemed twice at once.
- Fix: `write_txn()` with `BEGIN IMMEDIATE` and `rowcount` checks (section 4.1).

**B14 (H) — Missing input validation.**
- Where: all handlers use `request.json or {}` (non-JSON content type raises 415/400 from Flask) and then `.strip()` on values that could be `null`/numbers (`AttributeError` → 500). Nothing validates email format, password length (also on `register_manager`, CI:L428-440), non-empty `fullname`, team existence, player existence, or the series status enum.
- Fix: shared helpers `json_body`, `str_field`, `email_field`, `password_field` (section 4.1).

**B15 (H) — Password hashing is not the claimed PBKDF2:SHA256.**
- Where: CI:L176 says PBKDF2:SHA256; CI:L195 and L440 call `generate_password_hash(password)` with defaults. Werkzeug 3.x defaults to **scrypt**, 2.x to `pbkdf2:sha256`. The behaviour depends on the installed version.
- Fix: pass `method='pbkdf2:sha256'` explicitly everywhere (register, register_manager, change_password, `manage.py create-admin`, password reset).

**B16 (H) — Manager player scope is enforced outside the write, and PUT may move players.**
- Where: CI:L467-474 reads the player's team in one query and writes later. Nothing shows that `teamName` is stripped from a manager's `PUT /api/players/<pid>` payload (matrix CI:L639 says only "player update fields"), so a manager may be able to move their own player to another team or set a different country. **[VERIFY]**
- Fix: whitelist editable fields, drop team/country for managers, put the scope into `WHERE` and check `rowcount` (section 4.5).

**B17 (H) — Managers registered after a series is created never get the squad request.**
- Where: dispatch only runs at series creation/update for managers that already exist (CI:L399-412). A team whose manager registers later (or is replaced after a revoke) never sees the request in the inbox even though the series is upcoming and the squad is not final.
- Fix: `backfill_squad_requests()` inside `register_manager` and `reinstate_manager` (section 4.7).

**B18 (H) — `reassign_player` is under-validated and leaves stale squad rows.**
- Where: CI:L333-352. Missing: player exists (nonexistent `pid` returns 200), `teamName` non-empty and exists, case-insensitive join (the lock query joins `ssp.teamName = sub.teamName` exactly, other queries use `LOWER`), removal of the player from the old team's **draft** squads, `record_change`. The Admin constraint also says "assigning players to **countries** and teams": CI shows no country assignment. **[VERIFY]**
- Fix: section 4.5.

**B19 (H) — Deleting a team fails if it has managers, invitations, or players.**
- Where: `DELETE /api/teams/<name>` (CI:L629). `users.teamName` and `invitations.teamName` reference `Team` without `ON DELETE`. CI only mentions the "participating series" 409.
- Fix: explicit 409 messages for each blocker (section 4.8).

**B20 (H) — Session handling can cause lock contention and stale streams.**
- Where: "Sliding expiry extends active sessions by 7 days per authenticated touch" (CI:L47) means a write on **every** authenticated request, including every poll, on a single-writer SQLite DB. Also, an already-open SSE stream keeps running after a manager is revoked.
- Fix: only extend expiry when `lastSeen` is older than 1 hour; SSE loop re-checks `users.status` every iteration and closes on revoke.

### Medium

**B21 (M) — `access()` footguns.** `@access()` with no roles lets any authenticated user in (CI:L260 only checks `if normalized_roles and ...`). `public=True` skips the revoked-account check. Fix in section 4.1.

**B22 (M) — Team-name case inconsistency.** Some queries use `LOWER(teamName)`, others exact match; `SquadSubmission` has primary key `(seriesID, teamName)` with default BINARY collation, so `Pakistan` and `pakistan` can create two submission rows. Fix: always resolve the canonical team name from `Team` first, and compare with `COLLATE NOCASE`.

**B23 (M) — Status codes differ from the CI matrix.** `invite_manager` returns 200 (CI:L326) but the matrix says 201 (CI:L612). Align code and docs.

**B24 (M) — Branding.** `PUT /api/admin/settings` returns success and records a change even when `siteName` is empty (CI:L289-293), has no length limit, and the logo upload is not shown **[VERIFY]** (extension and image-header validation, size limit, safe filename).

**B25 (M) — Decision needed: unauthenticated reads.** All `GET` data routes are `public=True`, so visitors without an account can read players/teams/series. The constraints give read access to **Fans** (registered accounts). See decision D1.

**B26 (M) — Documentation drift.** CI section 5 (matches purge, 250 players) is unrelated to the constraints, and the table names differ across sections (see rule 2 in section 0).

**B27 (M) — `PUT /api/me` silently ignores forbidden fields.** CI:L217 and L594 say it must **reject** `role`, `teamName`, `status`; the code only whitelists. Return 400 if those keys are present.

---

## 3. Decisions the owner must confirm (defaults are used if not answered)

| ID | Question | Default used in this plan |
|---|---|---|
| D1 | Should unauthenticated visitors read players/teams/series? | **No.** Data `GET`s require fan/manager/admin. Public stays: `/api/settings`, `/api/login`, `/api/register`, `/api/invitations/<token>`, `/api/register/manager`, static files. |
| D2 | Should Admin be able to write squads? | **No.** The constraints give squad operations only to Manager. Admin keeps read access to all squads. |
| D3 | Allowed status transitions | `upcoming → running → finished` only. No skipping, no going back. Starting needs at least 2 teams, all squads `final`. |
| D4 | What can a fan see of squads? | Only **final** squads. Drafts stay private to the owning manager and the admin. |
| D5 | What does "assign players to countries" mean? | If `Team` already represents the country, team assignment covers it. Otherwise add a `country` field on `Players`, editable by Admin only. |

---

## 4. Fix specifications (code)

### 4.1 `rbac.py` and shared helpers (fixes B01, B12, B13, B14, B15, B21)

**Replace `access()` (CI:L246-265):**

```python
def access(*allowed_roles, public=False):
    roles = frozenset(r.lower() for r in allowed_roles)
    if not public and not roles:
        raise ValueError("access() needs at least one role, or public=True")

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if public:
                return f(*args, **kwargs)
            user = getattr(g, 'user', None)
            if not user:
                return jsonify({'error': 'Authentication required'}), 401
            if user.get('status') != 'active':
                return jsonify({'error': 'Account revoked'}), 401
            if str(user.get('role', '')).lower() not in roles:
                return jsonify({'error': 'Forbidden'}), 403
            return f(*args, **kwargs)
        wrapper._rbac_policy = {'roles': sorted(roles), 'public': public}
        return wrapper
    return decorator
```

**Add a startup assertion (call once at the end of `app.py`, before `app.run`)**, so a mutating route can never be public again:

```python
PUBLIC_WRITE_ALLOWLIST = {'register', 'login', 'register_manager'}   # endpoint names

def assert_rbac_policies(app):
    problems = []
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith('/api/'):
            continue
        fn = app.view_functions[rule.endpoint]
        policy = getattr(fn, '_rbac_policy', None)
        if policy is None:
            problems.append(f"{rule.rule} has no @access policy")
            continue
        writes = rule.methods & {'POST', 'PUT', 'PATCH', 'DELETE'}
        if writes and policy['public'] and rule.endpoint not in PUBLIC_WRITE_ALLOWLIST:
            problems.append(f"{rule.rule} {sorted(writes)} must not be public")
    if problems:
        raise RuntimeError("RBAC policy violations:\n  " + "\n  ".join(problems))
```

**Replace the weak deny-by-default block (CI:L565-573)** so unknown endpoints return 404, not 403:

```python
endpoint = request.endpoint
if endpoint is None:
    return                       # let Flask return 404
view_func = app.view_functions.get(endpoint)
if getattr(view_func, '_rbac_policy', None) is None:
    return jsonify({'error': 'Access policy undefined (deny-by-default)'}), 403
```

**Atomic write transaction (fixes B13).** `get_db()` keeps working for reads. Add:

```python
from contextlib import contextmanager
import sqlite3

def new_conn():
    conn = sqlite3.connect(DB_PATH, timeout=5, isolation_level=None)  # manual transactions
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    conn.execute('PRAGMA busy_timeout = 5000')
    conn.execute('PRAGMA journal_mode = WAL')
    return conn

@contextmanager
def write_txn():
    """All write handlers use this. Guards and writes share one IMMEDIATE transaction."""
    conn = new_conn()
    try:
        conn.execute('BEGIN IMMEDIATE')
        yield conn
        conn.execute('COMMIT')          # a `return jsonify(...)` inside the with-block still commits
    except Exception:
        if conn.in_transaction:
            conn.execute('ROLLBACK')
        raise
    finally:
        conn.close()
```

**Errors and validation helpers:**

```python
import re
class ApiError(Exception):
    def __init__(self, message, status=400, **extra):
        self.message, self.status, self.extra = message, status, extra

@app.errorhandler(ApiError)
def _api_error(e):
    return jsonify({'error': e.message, **e.extra}), e.status

@app.errorhandler(sqlite3.IntegrityError)      # safety net only; prefer explicit checks
def _integrity(e):
    return jsonify({'error': 'Conflict: the request violates a data constraint'}), 409

def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError('A JSON object body is required', 400)
    return data

def str_field(data, key, *, required=True, max_len=200):
    v = data.get(key)
    if v is None or v == '':
        if required:
            raise ApiError(f'{key} is required', 400)
        return ''
    if not isinstance(v, str):
        raise ApiError(f'{key} must be text', 400)
    v = v.strip()
    if required and not v:
        raise ApiError(f'{key} is required', 400)
    if len(v) > max_len:
        raise ApiError(f'{key} is too long (max {max_len})', 400)
    return v

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
def email_field(data, key='email'):
    v = str_field(data, key, max_len=254).lower()
    if not EMAIL_RE.match(v):
        raise ApiError('A valid email address is required', 400)
    return v

def password_field(data, key='password'):
    v = data.get(key)
    if not isinstance(v, str) or not (8 <= len(v) <= 128):
        raise ApiError('Password must be 8 to 128 characters', 400)
    return v

def hash_password(pw):
    return generate_password_hash(pw, method='pbkdf2:sha256')     # B15
```

Replace every bare `generate_password_hash(...)` (CI:L195, L440, `change_password`, `manage.py`) with `hash_password(...)`.

**Session sliding expiry (B20):** in the session resolver, update only when stale:

```sql
UPDATE sessions
SET lastSeen = datetime('now'), expiresAt = datetime('now','+7 days')
WHERE tokenHash = ? AND lastSeen < datetime('now','-1 hour')
```

### 4.2 Migration: normalize statuses and add DB-level guards (fixes B08, B03, B04)

Add a new ordered migration in `migrations.py` (idempotent):

```sql
-- B08: one canonical casing
UPDATE Series SET status = LOWER(status);

CREATE TRIGGER IF NOT EXISTS trg_series_status_ins
BEFORE INSERT ON Series
WHEN NEW.status NOT IN ('upcoming','running','finished')
BEGIN SELECT RAISE(ABORT,'invalid series status'); END;

CREATE TRIGGER IF NOT EXISTS trg_series_status_upd
BEFORE UPDATE OF status ON Series
WHEN NEW.status NOT IN ('upcoming','running','finished')
BEGIN SELECT RAISE(ABORT,'invalid series status'); END;

CREATE TRIGGER IF NOT EXISTS trg_series_terminal
BEFORE UPDATE OF status ON Series
WHEN OLD.status = 'finished' AND NEW.status <> 'finished'
BEGIN SELECT RAISE(ABORT,'finished series is terminal'); END;

-- B03/B04: DB-level squad guards (cannot be bypassed by any route)
CREATE TRIGGER IF NOT EXISTS trg_squad_player_in_team
BEFORE INSERT ON SeriesSquadPlayers
WHEN NOT EXISTS (SELECT 1 FROM Squad
                 WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE)
BEGIN SELECT RAISE(ABORT,'player does not belong to this team'); END;

CREATE TRIGGER IF NOT EXISTS trg_squad_not_locked
BEFORE INSERT ON SeriesSquadPlayers
WHEN EXISTS (SELECT 1 FROM SquadSubmission
             WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE
               AND status = 'final')
BEGIN SELECT RAISE(ABORT,'squad is final and locked'); END;
```

Notes:
- Do **not** add a `BEFORE DELETE` lock trigger on `SeriesSquadPlayers`: cascades from deleting a series would fire it and block legitimate deletes.
- Frontend: grep `series.js` for `'Upcoming'|'Running'|'Finished'` and compare case-insensitively; the API now returns lowercase.
- Keep `normalize_series_status()` (lowercase + enum check, raise `ApiError(400)` on unknown values).

### 4.3 Series lifecycle (fixes B08, B09, B06) — replaces CI:L358-393

```python
ALLOWED_TRANSITIONS = {'upcoming': {'running'}, 'running': {'finished'}, 'finished': set()}

@app.route('/api/series/<int:series_id>/status', methods=['PUT'])
@access('admin')
def update_series_status(series_id):
    new_status = normalize_series_status(json_body().get('status'))   # raises ApiError(400) if invalid
    with write_txn() as conn:
        series = conn.execute("SELECT seriesID, LOWER(status) AS status FROM Series WHERE seriesID=?",
                              (series_id,)).fetchone()
        if not series:
            raise ApiError('Series not found', 404)
        cur = series['status']
        if new_status == cur:
            return jsonify({'success': True, 'status': cur})
        if new_status not in ALLOWED_TRANSITIONS[cur]:
            raise ApiError(f'Invalid transition {cur} -> {new_status}', 409)

        if cur == 'upcoming' and new_status == 'running':
            teams = conn.execute("SELECT teamName FROM SeriesTeams WHERE seriesID=?", (series_id,)).fetchall()
            if len(teams) < 2:
                raise ApiError('A series needs at least 2 teams to start', 409)
            missing = conn.execute('''
                SELECT st.teamName FROM SeriesTeams st
                LEFT JOIN SquadSubmission sub
                       ON sub.seriesID = st.seriesID AND sub.teamName = st.teamName COLLATE NOCASE
                WHERE st.seriesID = ? AND COALESCE(sub.status,'pending') <> 'final'
            ''', (series_id,)).fetchall()
            if missing:
                names = [m['teamName'] for m in missing]
                raise ApiError('Cannot start series: squads not finalized: ' + ', '.join(names),
                               409, missingTeams=names)

        conn.execute("UPDATE Series SET status=? WHERE seriesID=?", (new_status, series_id))
        record_audit(conn, g.user['id'], 'SERIES_STATUS', series_id, f'{cur} -> {new_status}')
        record_change(conn, 'series', series_id, 'status')                       # B06
        return jsonify({'success': True, 'status': new_status})
```

### 4.4 Squad service (fixes B03, B04, B22, B06) — replaces CI:L494-516 and the legacy route

One function does all squad writes. Routes:

- `PUT /api/series/<id>/squad/own` → `save_squad(..., final=False)`
- `POST /api/series/<id>/squad/own/submit` → `save_squad(..., final=True)`
- **Delete** the write half of `manage_series_squad_legacy` (`POST /api/series/<id>/teams/<name>/squad`). Keep `GET` only, protected with `@access('fan','manager','admin')` and `can_view_squad()`. Update `series.js` `handleSaveSquad` to call only the two `own` endpoints.

```python
def clean_player_ids(raw):
    if not isinstance(raw, list):
        raise ApiError('playerIDs must be a list', 400)
    out, seen = [], set()
    for x in raw:
        if isinstance(x, bool) or not isinstance(x, int):
            if isinstance(x, str) and x.isdigit():
                x = int(x)
            else:
                raise ApiError('playerIDs must be integers', 400)
        if x in seen:
            raise ApiError('Duplicate players in squad', 400)
        seen.add(x); out.append(x)
    return out

def save_squad(conn, actor, series_id, raw_ids, final):
    ids = clean_player_ids(raw_ids)
    if len(ids) > 30:
        raise ApiError('Too many players selected', 400)

    series = conn.execute("SELECT LOWER(status) AS status FROM Series WHERE seriesID=?", (series_id,)).fetchone()
    if not series:
        raise ApiError('Series not found', 404)
    if series['status'] != 'upcoming':
        raise ApiError('Squads can only be changed while the series is upcoming', 409)

    # team is ALWAYS the caller's team, resolved to its canonical spelling and checked for enrolment
    enrolled = conn.execute(
        "SELECT teamName FROM SeriesTeams WHERE seriesID=? AND teamName=? COLLATE NOCASE",
        (series_id, actor['teamName'])).fetchone()
    if not enrolled:
        raise ApiError('Your team is not part of this series', 403)
    team = enrolled['teamName']

    if ids:
        q = ','.join('?' * len(ids))
        owned = conn.execute(
            f"SELECT COUNT(*) c FROM Squad WHERE teamName=? COLLATE NOCASE AND playerID IN ({q})",
            (team, *ids)).fetchone()['c']
        if owned != len(ids):
            raise ApiError('Squad contains players that are not in your team', 400)
    if final and len(ids) < 11:
        raise ApiError('A minimum of 11 players is required to finalize the squad', 400)

    sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID=? AND teamName=?",
                       (series_id, team)).fetchone()
    if sub and sub['status'] == 'final':
        raise ApiError('Squad has already been finalized and locked', 409)

    conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID=? AND teamName=?", (series_id, team))
    conn.executemany("INSERT INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (?,?,?)",
                     [(series_id, team, pid) for pid in ids])
    status = 'final' if final else 'draft'
    conn.execute('''
        INSERT INTO SquadSubmission (seriesID, teamName, status, submittedBy, updated, finalizedAt)
        VALUES (?, ?, ?, ?, datetime('now'), CASE WHEN ?='final' THEN datetime('now') END)
        ON CONFLICT(seriesID, teamName) DO UPDATE SET
            status=excluded.status, submittedBy=excluded.submittedBy,
            updated=excluded.updated, finalizedAt=excluded.finalizedAt
        WHERE SquadSubmission.status <> 'final'
    ''', (series_id, team, status, actor['id'], status))
    # drafts are private to the team; a final squad is visible to everyone
    record_change(conn, 'squads', f'{series_id}:{team}', status, scope_team=None if final else team)
    return team, status

@app.route('/api/series/<int:series_id>/squad/own', methods=['PUT'])
@access('manager')
def save_own_squad_draft(series_id):
    with write_txn() as conn:
        team, status = save_squad(conn, g.user, series_id, json_body().get('playerIDs'), final=False)
        return jsonify({'success': True, 'status': status, 'teamName': team})

@app.route('/api/series/<int:series_id>/squad/own/submit', methods=['POST'])
@access('manager')
def submit_own_squad_final(series_id):
    with write_txn() as conn:
        team, status = save_squad(conn, g.user, series_id, json_body().get('playerIDs'), final=True)
        return jsonify({'success': True, 'status': status, 'teamName': team})
```

**Visibility (S2) — one function for every squad read** (`GET /api/series/<id>`, `GET /api/series`, `GET .../squad`):

```python
def can_view_squad(user, team_name, sub_status):
    if user['role'] == 'admin':
        return True
    if sub_status == 'final':                      # D4: fans and rival managers see final squads only
        return True
    return user['role'] == 'manager' and (user['teamName'] or '').lower() == team_name.lower()
```

In `GET /api/series` readiness stats, count only `final` submissions for non-admin callers so draft progress of rivals is not exposed.

### 4.5 Player routes (fixes B02, B16, B18) — replaces CI:L455-475

Split the combined route. Roles and scope are enforced by decorator **and** by SQL.

```python
PLAYER_EDITABLE = {...}   # [VERIFY] list real editable Players columns (name, role, DOB, batting/bowling style, ...)

def player_scope(user):
    if user['role'] == 'admin':
        return '1=1', ()
    if user['role'] == 'manager':
        return ("playerID IN (SELECT playerID FROM Squad WHERE teamName = ? COLLATE NOCASE)",
                (user['teamName'],))
    return '0=1', ()

@app.route('/api/players', methods=['GET'])
@access('fan', 'manager', 'admin')
def list_players(): ...        # unchanged body; canEdit computed server-side via player_scope

@app.route('/api/players', methods=['POST'])
@access('admin', 'manager')
def create_player():
    data = json_body()
    team = g.user['teamName'] if g.user['role'] == 'manager' else str_field(data, 'teamName')
    ...                         # insert player + Squad row inside write_txn(); managers can never choose the team
    # record_change(conn, 'players', new_id, 'created')

@app.route('/api/players/<int:pid>', methods=['PUT'])
@access('admin', 'manager')
def update_player(pid):
    data = json_body()
    fields = {k: data[k] for k in PLAYER_EDITABLE if k in data}
    if g.user['role'] == 'manager':
        for forbidden in ('teamName', 'country'):          # managers cannot move or re-assign players
            fields.pop(forbidden, None)
    if not fields:
        raise ApiError('No editable fields supplied', 400)
    with write_txn() as conn:
        if not conn.execute("SELECT 1 FROM Players WHERE playerID=?", (pid,)).fetchone():
            raise ApiError('Player not found', 404)
        scope_sql, scope_args = player_scope(g.user)
        sets = ', '.join(f'{k}=?' for k in fields)          # keys come from the whitelist only
        cur = conn.execute(f'UPDATE Players SET {sets} WHERE playerID=? AND {scope_sql}',
                           (*fields.values(), pid, *scope_args))
        if cur.rowcount == 0:
            raise ApiError('Forbidden: you can only manage players of your own team', 403)
        record_change(conn, 'players', pid, 'updated')
        return jsonify({'success': True})

@app.route('/api/players/<int:pid>', methods=['DELETE'])
@access('admin', 'manager')
def delete_player(pid):
    with write_txn() as conn:
        if not conn.execute("SELECT 1 FROM Players WHERE playerID=?", (pid,)).fetchone():
            raise ApiError('Player not found', 404)
        if conn.execute('''SELECT 1 FROM SeriesSquadPlayers ssp
                           JOIN SquadSubmission sub ON sub.seriesID=ssp.seriesID AND sub.teamName=ssp.teamName
                           JOIN Series s ON s.seriesID=ssp.seriesID
                           WHERE ssp.playerID=? AND sub.status='final' AND LOWER(s.status)<>'finished'
                        ''', (pid,)).fetchone():
            raise ApiError('Player is locked in a finalized squad', 409)
        scope_sql, scope_args = player_scope(g.user)
        conn.execute("DELETE FROM SeriesSquadPlayers WHERE playerID=?", (pid,))   # remove from drafts
        cur = conn.execute(f'DELETE FROM Players WHERE playerID=? AND {scope_sql}', (pid, *scope_args))
        if cur.rowcount == 0:
            raise ApiError('Forbidden: you can only manage players of your own team', 403)
        record_change(conn, 'players', pid, 'deleted')
        return jsonify({'success': True})
```

(Because `write_txn` rolls back on any exception, the `SeriesSquadPlayers` delete is undone when the scope check fails.)

The portrait route stays `@access('admin','manager')` but must use `player_scope` in the same way before saving the file, and must write the file only after the DB check passes.

**`reassign_player` (CI:L333-352), corrected:**

```python
@app.route('/api/players/<int:pid>/assignment', methods=['PUT'])
@access('admin')
def reassign_player(pid):
    new_team_in = str_field(json_body(), 'teamName')
    with write_txn() as conn:
        if not conn.execute("SELECT 1 FROM Players WHERE playerID=?", (pid,)).fetchone():
            raise ApiError('Player not found', 404)
        team = conn.execute("SELECT teamName FROM Team WHERE teamName=? COLLATE NOCASE",
                            (new_team_in,)).fetchone()
        if not team:
            raise ApiError('Target team not found', 404)
        locked = conn.execute('''
            SELECT s.seriesName FROM SeriesSquadPlayers ssp
            JOIN Series s ON s.seriesID = ssp.seriesID
            JOIN SquadSubmission sub ON sub.seriesID = ssp.seriesID AND sub.teamName = ssp.teamName
            WHERE ssp.playerID=? AND sub.status='final' AND LOWER(s.status) IN ('upcoming','running')
        ''', (pid,)).fetchone()
        if locked:
            raise ApiError(f'Player is locked in a finalized squad for "{locked["seriesName"]}"', 409)
        conn.execute("DELETE FROM SeriesSquadPlayers WHERE playerID=?", (pid,))      # drop stale draft entries
        conn.execute("UPDATE Squad SET teamName=? WHERE playerID=?", (team['teamName'], pid))
        record_audit(conn, g.user['id'], 'PLAYER_REASSIGN', pid, team['teamName'])
        record_change(conn, 'players', pid, 'reassigned')
        return jsonify({'success': True, 'teamName': team['teamName']})
```

Country (D5): if a `country` column is needed, add it to `PLAYER_EDITABLE` and allow it only when `g.user['role']=='admin'` (already dropped for managers above).

### 4.6 Real-time change log and events (fixes B06, B07, B20)

Design rule: change events are **invalidation hints** (entity, key, action). Clients refetch through the normal RBAC-protected `GET`s. Draft squad events carry `scopeTeam`, so only that team's manager and admins receive them.

**Coverage table: every handler below must call `record_change` inside its `write_txn`:**

| Handler | entity | action | scope |
|---|---|---|---|
| `register`, `register_manager` | `users` / `managers` | created / registered | none |
| `me_profile` PUT, avatar upload/delete | `users` | updated | none |
| `update_branding_settings`, logo upload | `settings` | updated | none |
| `invite_manager`, `revoke_invitation` | `managers` | invited / invite_revoked | none |
| `revoke_manager`, `reinstate_manager`, `delete_manager` | `managers` | revoked / reinstated / deleted | none |
| team create/update/delete/flag | `teams` | created / updated / deleted | none |
| player create/update/delete/portrait/assignment | `players` | per action | none |
| series create/update/delete | `series` | per action | none |
| `update_series_status` | `series` | status | none |
| series-create dispatch (CI:L399-412) | `notifications` | created | `scope_user_id = manager id` (one per manager) |
| `save_squad` draft | `squads` | draft | `scope_team = team` |
| `save_squad` final | `squads` | final | none |
| mark read / read-all | `notifications` | read | `scope_user_id = caller` |

**Scoped read of the log** (used by both `/api/changes` and the SSE loop):

```python
def visible_changes(conn, user, since, limit=200):
    if user['role'] == 'admin':
        return conn.execute("SELECT * FROM change_log WHERE seq>? ORDER BY seq LIMIT ?", (since, limit)).fetchall()
    return conn.execute('''
        SELECT * FROM change_log
        WHERE seq > ?
          AND (scopeTeam   IS NULL OR scopeTeam = ? COLLATE NOCASE)
          AND (scopeUserID IS NULL OR scopeUserID = ?)
        ORDER BY seq LIMIT ?
    ''', (since, user.get('teamName') or '', user['id'], limit)).fetchall()
```

Route policies:
- `POST /api/events/ticket` → `@access('fan','manager','admin')`; ticket stores `userID`, single use, 30 s.
- `GET /api/events` → `public=True` is acceptable **only** because it requires a valid ticket; resolve the user from the ticket, apply `visible_changes`, and on each loop check `users.status='active'` and close the stream if not.
- `GET /api/changes` → `@access('fan','manager','admin')`, use `visible_changes`.
- Add startup pruning: `DELETE FROM change_log WHERE created < datetime('now','-7 days')`.

### 4.7 Manager lifecycle (fixes B05, B10, B11, B12, B13, B17, B23)

**`invite_manager` (replaces CI:L300-327):**

```python
@app.route('/api/admin/managers/invite', methods=['POST'])
@access('admin')
def invite_manager():
    data = json_body()
    team_in, email = str_field(data, 'teamName'), email_field(data)
    with write_txn() as conn:
        team = conn.execute("SELECT teamName FROM Team WHERE teamName=? COLLATE NOCASE", (team_in,)).fetchone()
        if not team:
            raise ApiError('Team not found', 404)
        team_name = team['teamName']
        # B11: stale invites must not occupy the slot
        conn.execute('''UPDATE invitations SET revokedAt=datetime('now')
                        WHERE teamName=? AND usedAt IS NULL AND revokedAt IS NULL
                          AND expiresAt <= datetime('now')''', (team_name,))
        if conn.execute("SELECT 1 FROM users WHERE teamName=? AND role='manager' AND status='active'",
                        (team_name,)).fetchone():
            raise ApiError(f'Team "{team_name}" already has an active manager', 409)
        if conn.execute("SELECT 1 FROM invitations WHERE teamName=? AND usedAt IS NULL AND revokedAt IS NULL",
                        (team_name,)).fetchone():
            raise ApiError(f'Team "{team_name}" already has an open invitation', 409)
        if conn.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            raise ApiError('That email already belongs to an existing account', 409)

        raw = secrets.token_urlsafe(32)
        conn.execute('''INSERT INTO invitations (tokenHash, teamName, email, createdBy, expiresAt)
                        VALUES (?, ?, ?, ?, datetime('now','+3 days'))''',          # B10: SQL clock only
                     (hash_token(raw), team_name, email, g.user['id']))
        record_audit(conn, g.user['id'], 'MANAGER_INVITE', None, f'{team_name} / {email}')
        record_change(conn, 'managers', team_name, 'invited')
        return jsonify({'success': True, 'token': raw,
                        'inviteLink': f'/register-manager.html?token={raw}'}), 201      # B23
```

**`register_manager` (replaces CI:L422-449):**

```python
def backfill_squad_requests(conn, manager_id, team_name, sender_id):
    rows = conn.execute('''
        SELECT s.seriesID, s.seriesName
        FROM Series s
        JOIN SeriesTeams st ON st.seriesID = s.seriesID
        LEFT JOIN SquadSubmission sub ON sub.seriesID = s.seriesID AND sub.teamName = st.teamName
        WHERE st.teamName = ? COLLATE NOCASE AND LOWER(s.status) = 'upcoming'
          AND COALESCE(sub.status,'pending') <> 'final'
    ''', (team_name,)).fetchall()
    for r in rows:
        conn.execute('''INSERT OR IGNORE INTO notifications
                        (recipientID, senderID, type, title, body, seriesID, teamName)
                        VALUES (?, ?, 'squad_request', ?, ?, ?, ?)''',
                     (manager_id, sender_id, f'Squad Selection Request: {r["seriesName"]}',
                      f'Your team {team_name} is enrolled in {r["seriesName"]}. Please submit your 11+ player squad.',
                      r['seriesID'], team_name))
        record_change(conn, 'notifications', manager_id, 'created', scope_user_id=manager_id)

@app.route('/api/register/manager', methods=['POST'])
@access(public=True)
def register_manager():
    data = json_body()
    token = str_field(data, 'token', max_len=200)
    fullname = str_field(data, 'fullname')
    password = password_field(data)
    with write_txn() as conn:
        inv = conn.execute('''SELECT * FROM invitations
                              WHERE tokenHash=? AND usedAt IS NULL AND revokedAt IS NULL
                                AND expiresAt > datetime('now')''', (hash_token(token),)).fetchone()
        if not inv:
            raise ApiError('Invalid or expired invitation token', 400)
        used = conn.execute("UPDATE invitations SET usedAt=datetime('now') "
                            "WHERE id=? AND usedAt IS NULL AND revokedAt IS NULL", (inv['id'],))
        if used.rowcount != 1:
            raise ApiError('This invitation has already been used', 409)
        try:
            uid = conn.execute('''INSERT INTO users (fullname,email,password,role,teamName,status,createdBy)
                                  VALUES (?,?,?,'manager',?,'active',?)''',
                               (fullname, inv['email'], hash_password(password),
                                inv['teamName'], inv['createdBy'])).lastrowid
        except sqlite3.IntegrityError:
            raise ApiError('This email is already registered or the team already has a manager', 409)
        conn.execute("UPDATE invitations SET usedBy=? WHERE id=?", (uid, inv['id']))
        backfill_squad_requests(conn, uid, inv['teamName'], inv['createdBy'])       # B17
        raw_session = create_session(conn, uid, request.user_agent.string)
        record_change(conn, 'managers', inv['teamName'], 'registered')
        user_row = conn.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
        return jsonify({'success': True, 'token': raw_session, 'user': public_user(dict(user_row))}), 201
```

Raising inside the `except` rolls back the whole transaction, including the `usedAt` update, so the invitation stays usable.

**`delete_manager` (fixes B05):** before `DELETE FROM users WHERE id=? AND role='manager'`, inside the same `write_txn`:

```sql
UPDATE invitations      SET usedBy      = NULL WHERE usedBy      = :id;
UPDATE invitations      SET createdBy   = NULL WHERE createdBy   = :id;   -- only if the column allows NULL
UPDATE SquadSubmission  SET submittedBy = NULL WHERE submittedBy = :id;
UPDATE users            SET createdBy   = NULL WHERE createdBy   = :id;
UPDATE notifications    SET senderID    = NULL WHERE senderID    = :id;
DELETE FROM sessions    WHERE userID    = :id;
```

`invitations.createdBy` is `NOT NULL` in CI:L111, so it only matters for admins; a manager never creates invitations, so skip that line for managers. Also reject the call (404) if the id is not a manager, so an admin cannot delete another admin through this route. Call `record_change(conn,'managers',team,'deleted')`. **Optional hardening migration:** rebuild `invitations`, `SquadSubmission`, `notifications`, and `users` with `ON DELETE SET NULL` on the four user-reference columns.

**`revoke_manager` / `reinstate_manager`:** use `write_txn`; revoke deletes the user's sessions in the same transaction; reinstate catches the unique-index conflict and returns 409, then calls `backfill_squad_requests()`; both call `record_change`.

### 4.8 Teams, profile, branding (fixes B01, B19, B24, B27)

**Split team routes (CI:L481-488):**

```python
@app.route('/api/teams', methods=['GET'])            @access('fan','manager','admin')   # list
@app.route('/api/teams', methods=['POST'])           @access('admin')
@app.route('/api/teams/<name>', methods=['GET'])     @access('fan','manager','admin')
@app.route('/api/teams/<name>', methods=['PUT'])     @access('admin')
@app.route('/api/teams/<name>', methods=['DELETE'])  @access('admin')
@app.route('/api/teams/<name>/flag', methods=['POST']) @access('admin')
```

(each decorator pair above belongs on its own function; written compactly here.)

Team delete must return a specific 409 before attempting the delete:

```python
blockers = {
  'participates in a series':  "SELECT 1 FROM SeriesTeams WHERE teamName=? COLLATE NOCASE",
  'has players assigned':      "SELECT 1 FROM Squad WHERE teamName=? COLLATE NOCASE",
  'has a manager account':     "SELECT 1 FROM users WHERE teamName=? COLLATE NOCASE",
  'has invitations':           "SELECT 1 FROM invitations WHERE teamName=? COLLATE NOCASE",
}
for reason, sql in blockers.items():
    if conn.execute(sql, (name,)).fetchone():
        raise ApiError(f'Cannot delete team: it {reason}', 409)
```

**`PUT /api/me` (CI:L220-240):** reject forbidden keys, validate, and handle duplicate email:

```python
data = json_body()
if {'role', 'teamName', 'status'} & data.keys():
    raise ApiError('role, teamName and status cannot be changed', 400)
fullname = str_field(data, 'fullname')
email = email_field(data) if data.get('email') else g.user['email']
with write_txn() as conn:
    try:
        conn.execute("UPDATE users SET fullname=?, email=? WHERE id=?", (fullname, email, g.user['id']))
    except sqlite3.IntegrityError:
        raise ApiError('That email is already in use', 409)
    record_change(conn, 'users', g.user['id'], 'updated')
    ...
```

**Branding (CI:L283-294):** require a non-empty `siteName` (max 60 chars) or a logo; return 400 otherwise. Logo upload **[VERIFY]**: allowed extensions, magic-byte image check, 2 MB limit, `secure_filename` plus random name, served from a static uploads folder, old file removed after the DB commit. The same checks apply to avatar, portrait and flag uploads.

### 4.9 Series create/update dispatch (A6, B06)

In the series create/update handlers (CI:L399-412):
- Wrap everything in one `write_txn()`.
- Validate: `seriesName` non-empty, `format` in the allowed set, `teams` is a list of distinct existing teams (resolve canonical names, at least 2), status forced to `'upcoming'`.
- Insert `SeriesTeams` rows and a `SquadSubmission(status='pending')` row for every team.
- For each active manager, insert the notification and call `record_change(conn,'notifications',mgr_id,'created',scope_user_id=mgr_id)`; finish with `record_change(conn,'series',series_id,'created')`.
- On `PUT`, refuse to change the team list unless the series is `upcoming`; removing a team deletes its `SquadSubmission` and `SeriesSquadPlayers` rows and its `squad_request` notification; added teams get the same dispatch as above.
- On `DELETE`, keep the cascade, and call `record_change`.

---

## 5. Implementation order

| Phase | Work | Files | Done when |
|---|---|---|---|
| 0 | Back up `cricket_stats.db` and the project. Write the test suite from section 6 and run it to record the **current failures**. | `tests/` | Baseline failures list saved |
| 1 | New migration: normalize series status, triggers (4.2). | `migrations.py` | Migration is idempotent; status values all lowercase |
| 2 | `rbac.py` and helpers: new `access`, `assert_rbac_policies`, `write_txn`, `ApiError`, validators, `hash_password`, deny-by-default fix. | `rbac.py`, `app.py` | App refuses to start if any write route is public |
| 3 | Split every `public=True` mutating route (teams, players, series) into per-method routes with `@access`. Apply D1 to read routes. | `app.py` | B01, B02 tests pass |
| 4 | Squad service + remove legacy write route + `can_view_squad` on all reads. | `app.py`, `series.js` | B03, B04 tests pass |
| 5 | Players scoped SQL, reassign, lifecycle, series create/update dispatch. | `app.py` | B08, B09, B16, B18 pass |
| 6 | Manager lifecycle: invite, register, revoke, reinstate, delete, backfill. | `app.py`, `admin.js`, `register-manager.js` | B05, B10-B13, B17 pass |
| 7 | `record_change` everywhere + scoped `/api/changes` and SSE + pruning + session touch throttling. | `app.py`, `events.js` | B06, B07, B20 pass |
| 8 | Frontend: **show the Select Squad button only to Managers, only on their own team's row (section 8.1)**; remove calls to deleted routes, case-insensitive status handling, show 409/400 messages from `error`, hide Admin-only controls for other roles using server `canEdit`, redirect unauthenticated users to login (D1). | all `*.js` | Manual role walkthrough passes |
| 9 | Update `CONSTRAINTS_IMPLEMENTATION.md` to match the code (section 5 of CI can be dropped). | docs | Doc matches routes |

---

## 6. Test plan (pytest, Flask test client, temp DB)

Create fixtures: one admin, two teams (`A`, `B`) each with 12 players, one active manager per team, one fan, one upcoming series with both teams.

**Role matrix** (`(role, method, path, body) → expected status`):

| Case | Expected |
|---|---|
| fan `POST/PUT/DELETE` on `/api/players`, `/api/teams`, `/api/series`, any squad route, any `/api/admin/*` | 403 |
| fan `PUT /api/me {"fullname":"x","role":"admin"}` | 400, role unchanged |
| unauthenticated `GET /api/players`, `/api/changes` | 401 (D1) |
| manager A `PUT /api/players/<player of B>` | 403, row unchanged |
| manager A `PUT /api/players/<own>` with `teamName:"B"` | 200, team still A |
| manager A `DELETE` player of B | 403, row still exists |
| manager A `PUT /api/teams/B`, `POST /api/teams`, `POST /api/admin/managers/invite` | 403 |
| manager A submit squad with 11 players incl. one from B | 400 |
| manager A submit `[5]*11` | 400 (duplicates) |
| manager A submit 10 valid players | 400 (min 11) |
| manager A submit for a series A is not enrolled in | 403 |
| manager A submit valid squad twice | 200 then 409 |
| manager A `PUT` draft after final | 409 |
| manager A `GET` squad of B while B is draft | hidden/403; after B is final → visible |
| fan `GET /api/series/<id>` | draft squads empty; final squads present |
| direct SQL insert into `SeriesSquadPlayers` for a player of another team | trigger aborts |
| legacy `POST /api/series/<id>/teams/A/squad` | 404/405 (route removed) |

**Admin and lifecycle:**

| Case | Expected |
|---|---|
| admin invite for team with active manager | 409 |
| admin invite twice for the same team | 201 then 409 |
| invite whose `expiresAt` is in the past, then re-invite | 201 (stale invite auto-revoked) |
| invite for unknown team / invalid email | 404 / 400 (never 500) |
| redeem the same token twice, concurrently (2 threads) | exactly one 201, other 400/409 |
| register manager with existing email | 409 |
| delete a manager who registered via invite and submitted a squad | 200 |
| series create | one `squad_request` notification per active manager, `change_log` rows written |
| manager registers after series creation | inbox shows the series request |
| status `upcoming → finished` | 409 |
| status `running → upcoming`, `finished → running` | 409 |
| start series with a non-final squad / fewer than 2 teams | 409 with `missingTeams` |
| reassign player in a final squad of an upcoming series (stored status in mixed case before the migration) | 409 |
| reassign to unknown team / unknown player | 404 |
| delete team that has a manager or players | 409 with reason |
| change branding as manager | 403; empty `siteName` as admin → 400 |

**System:**

| Case | Expected |
|---|---|
| each write endpoint above | `MAX(seq)` of `change_log` increases by at least 1 in the same request |
| manager B polls `/api/changes` after manager A saves a draft | draft event is **not** returned; after final it is returned |
| revoked manager's token on any route | 401 |
| `assert_rbac_policies(app)` | passes; fails when a test route is added as public `POST` |
| two concurrent writes to the DB | no 500 and no "database is locked" |

---

## 7. Definition of done

1. App fails to start if any `/api/` route lacks `@access`, or any non-allowlisted write route is public.
2. All tests in section 6 pass.
3. No handler returns 500 for malformed input, duplicate data, or a missing referenced row.
4. Every mutation writes to `change_log`, and clients see the update without a manual refresh.
5. A manager cannot read, write, or finalize anything belonging to another team, even by crafting requests directly (checked by SQL scope and by DB triggers).
6. The Admin can create, list, revoke and delete managers (one active per team), including after invitations expired and after the manager has submitted squads.
7. `CONSTRAINTS_IMPLEMENTATION.md` is updated to describe the real code.

---

## 8. Addendum — "Select Squad" must be Manager-only and own-team-only (confirms B04 / D2)

**Symptom reported:** the *Select Squad* option is visible to, and usable by, the Admin (and can be pointed at other teams). Only a Manager may select a squad, and only for their own team. Admin and Fan are read-only on squads.

**Root causes**
1. Backend: the legacy route `GET/POST /api/series/<id>/teams/<name>/squad` is `public=True` and accepts the team name from the URL, so any role and any team can reach the selector (CI:L660-661).
2. Frontend: `series.js` renders the Select Squad button and opens `openSquadSelectorModal()` for everyone, using the team name from the row instead of the logged-in user's team (CI:L660, L661).

**Backend fix (no team name in the URL for selection)**

Keep `PUT /api/series/<id>/squad/own` and `POST /api/series/<id>/squad/own/submit` from section 4.4, and add the selector-data endpoint. The team always comes from `g.user['teamName']`:

```python
@app.route('/api/series/<int:series_id>/squad/own', methods=['GET'])
@access('manager')                      # admin and fan get 403
def get_own_squad(series_id):
    with get_db() as conn:
        enrolled = conn.execute(
            "SELECT teamName FROM SeriesTeams WHERE seriesID=? AND teamName=? COLLATE NOCASE",
            (series_id, g.user['teamName'])).fetchone()
        if not enrolled:
            raise ApiError('Your team is not part of this series', 403)
        team = enrolled['teamName']
        roster = conn.execute('''SELECT p.* FROM Players p
                                 JOIN Squad s ON s.playerID = p.playerID
                                 WHERE s.teamName = ? COLLATE NOCASE''', (team,)).fetchall()
        selected = [r['playerID'] for r in conn.execute(
            "SELECT playerID FROM SeriesSquadPlayers WHERE seriesID=? AND teamName=?", (series_id, team))]
        sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID=? AND teamName=?",
                           (series_id, team)).fetchone()
        status = sub['status'] if sub else 'pending'
        series = conn.execute("SELECT LOWER(status) AS s FROM Series WHERE seriesID=?", (series_id,)).fetchone()
        return jsonify({'teamName': team, 'roster': [dict(r) for r in roster],
                        'selectedIDs': selected, 'status': status,
                        'isLocked': status == 'final' or (series and series['s'] != 'upcoming')})
```

Delete the legacy `POST /api/series/<id>/teams/<name>/squad`. Keep `GET /api/series/<id>/teams/<name>/squad` only as a **read-only viewer** with `@access('fan','manager','admin')` and `can_view_squad()` (section 4.4), and never return the editable roster or a lock flag from it.

In the series detail response (`GET /api/series/<id>`), add one server-computed flag per team so the UI never decides this itself:

```python
t_dict['canSelectSquad'] = (
    user['role'] == 'manager'
    and (user['teamName'] or '').lower() == t_name.lower()
    and series_status == 'upcoming'
    and squad_status != 'final'
)
```

**Frontend fix (`series.js`)**

```js
// 1) Render the button only when the server says so
function renderTeamRow(series, t) {
  const selectBtn = t.canSelectSquad
    ? `<button class="btn" data-series="${series.seriesID}" data-action="select-squad">Select Squad</button>`
    : '';
  const viewBtn = `<button class="btn btn-ghost" data-series="${series.seriesID}"
                           data-team="${escapeAttr(t.teamName)}" data-action="view-squad">View Squad</button>`;
  return `...${selectBtn}${viewBtn}...`;
}

// 2) Selector always uses the own-squad endpoints (no team name sent)
async function openSquadSelectorModal(seriesID) {
  if (!currentUser || currentUser.role !== 'manager') return;      // defence in depth, server enforces too
  const res = await api(`/api/series/${seriesID}/squad/own`);
  ...
}
async function handleSaveSquad(seriesID, playerIDs, isFinal) {
  const url = isFinal ? `/api/series/${seriesID}/squad/own/submit` : `/api/series/${seriesID}/squad/own`;
  return api(url, { method: isFinal ? 'POST' : 'PUT', body: JSON.stringify({ playerIDs }) });
}

// 3) Read-only squad viewer for admin / fan / rival managers uses the series detail data
//    (final squads only, per can_view_squad)
```

Also remove any Select Squad entry points on the admin pages (`admin.js`, `roster.js`) and in the series list actions menu for non-managers.

**Extra tests**
| Case | Expected |
|---|---|
| admin `GET/PUT/POST /api/series/<id>/squad/own*` | 403 |
| fan `GET/PUT/POST /api/series/<id>/squad/own*` | 403 |
| manager A, series A is not enrolled in | 403 |
| manager A `GET /api/series/<id>` | `canSelectSquad` true only on team A's row |
| admin / fan `GET /api/series/<id>` | `canSelectSquad` false on every row |
| legacy `POST /api/series/<id>/teams/A/squad` as admin or manager | 404/405 |
| UI (manual): log in as admin, then fan | no *Select Squad* button anywhere; *View Squad* shows final squads only |


### 8.1 UI rule: the Select Squad button is shown to Managers only

This is a hard requirement for the implementing agent, in addition to the server checks above.

| Viewer | Select Squad button | Squad access in the UI |
|---|---|---|
| Manager, on their **own** team's row, series `upcoming`, squad not final | **Visible** (`canSelectSquad === true`) | Opens the selector (own-squad endpoints) |
| Manager, on a **rival** team's row | Hidden | *View Squad* (final squads only) |
| Manager, own team, squad already final or series not upcoming | Hidden | *View Squad* (locked) |
| **Admin** | **Never rendered** | *View Squad* only |
| **Fan** | **Never rendered** | *View Squad* (final squads only) |
| Not logged in | Never rendered | Redirected to login (D1) |

Implementation rules:
1. Render the button only when the server flag `canSelectSquad` is `true`. Do not decide this from `localStorage`, a role string in the DOM, or the team name in the row.
2. Do not render the button and hide it with CSS. Leave it out of the HTML entirely for non-managers.
3. Search every JS file for squad-selector entry points and apply the same rule: `series.js` (series list, series detail, team rows, actions menu), `roster.js`, `admin.js`, `inbox.js` (the "squad request" notification link is allowed because only managers have an inbox).
4. `openSquadSelectorModal()` must also bail out when `currentUser.role !== 'manager'`, as a second guard. The server returns 403 for anyone else regardless.
5. After a manager finalizes the squad, or an `events.js` change event arrives for `squads` or `series`, re-render the rows so the button disappears without a page reload.

Acceptance check: log in as Admin, as Fan, as Manager A and as Manager B. Only Manager A sees exactly one Select Squad button per upcoming series that includes team A, and Manager B sees none on team A's row.
