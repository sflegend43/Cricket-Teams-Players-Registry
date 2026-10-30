# PART 8: Function Register

---

## 8.1 Backend Python Function Register

### Core Framework & Utilities (`app.py`, `rbac.py`, `media.py`, `migrations.py`)

| Function ID | File | Function Name | Scope / Decorators | Inputs | Outputs | Tables Touched | Primary Purpose & Why It Exists |
|---|---|---|---|---|---|---|---|
| `FUNC-PY-001` | `app.py` | `get_db(db_path)` | Internal Utility | `db_path` (default `DB_PATH`) | `sqlite3.Connection` | N/A | Opens a connection to `cricket_stats.db`, configures `Row` factory, enforces `PRAGMA foreign_keys = ON`, sets `busy_timeout = 5000`.<br>**Why:** Ensures every database query enforces referential integrity and waits for locks without throwing immediate busy errors. |
| `FUNC-PY-002` | `app.py` | `write_txn()` | Context Manager | None | Yields active `conn` | Any written | Custom context manager executing `conn.execute('BEGIN IMMEDIATE')`. Commits on clean exit, rolls back on exception.<br>**Why:** SQLite WAL mode allows concurrent readers; `BEGIN IMMEDIATE` serializes write transactions and eliminates writer concurrency race conditions. |
| `FUNC-PY-003` | `app.py` | `record_audit(conn, ...)` | Internal Helper | `conn, user_id, action, target, detail, ip` | None | `audit_log` | Inserts an immutable audit entry into `audit_log`.<br>**Why:** Compliance and security auditing of administrative and manager actions. |
| `FUNC-PY-004` | `app.py` | `record_change(conn, ...)` | Internal Helper | `conn, entity, key, action, team, user_id` | None | `change_log` | Inserts a transaction mutation record into `change_log`.<br>**Why:** Outbox pattern recording entity state changes for polling and synchronization. |
| `FUNC-PY-005` | `app.py` | `json_body()` | Request Parser | None | `dict` data | N/A | Parses `request.get_json()`. Raises `ApiError('Invalid JSON payload', 400)` if missing or malformed.<br>**Why:** Guarantees downstream handlers receive validated JSON dictionaries. |
| `FUNC-PY-006` | `app.py` | `str_field(data, ...)` | Field Validator | `data, key, required, max_len` | `str` value | N/A | Strips string whitespace, verifies non-empty if required, enforces length boundaries.<br>**Why:** Prevents SQL injection, whitespace pollution, and database text truncation. |
| `FUNC-PY-007` | `rbac.py` | `email_field(data, ...)` | Field Validator | `data, key='email'` | Validated email string | N/A | Validates email format using regex `^[^@\s]+@[^@\s]+\.[^@\s]+$`. Raises 400 if invalid.<br>**Why:** Standardizes RFC-compliant email inputs across registration and profile updates. |
| `FUNC-PY-008` | `rbac.py` | `password_field(data, ...)`| Field Validator | `data, key='password'` | Validated pw string | N/A | Enforces `8 <= len(v) <= 128`. Raises `ApiError('Password must be 8 to 128 characters', 400)`.<br>**Why:** Mandates robust password entropy and prevents DoS via excessively long strings. |
| `FUNC-PY-009` | `rbac.py` | `hash_password(pw)` | Crypto Helper | `pw` string | Hashed string | N/A | Calls `generate_password_hash(pw, method='pbkdf2:sha256')`.<br>**Why:** Standardizes high-security password hashing with 1,000,000 PBKDF2 rounds. |
| `FUNC-PY-010` | `rbac.py` | `hash_token(token)` | Crypto Helper | `token` string | 64-char hex string | N/A | Returns `hashlib.sha256(token.encode()).hexdigest()`.<br>**Why:** Ensures raw bearer and invitation tokens are never stored in the database; only cryptographic hashes are stored. |
| `FUNC-PY-011` | `rbac.py` | `is_throttled(key, ...)` | Rate Limiter | `key, max_attempts, window_sec` | `bool` | In-memory dict | Checks sliding timestamp window in `LOGIN_ATTEMPTS`.<br>**Why:** Thwarts brute-force credential stuffing and registration spam. |
| `FUNC-PY-012` | `rbac.py` | `access(*roles, public)` | Route Decorator | `*roles, public=False` | Wrapped route | `sessions`, `users` | Core RBAC gatekeeper. If public, bypasses auth. Otherwise extracts Bearer token, hashes it, queries `sessions`, validates expiry, slides `lastSeen`, and injects `g.user`. Raises 401 if unauthenticated, 403 if unauthorized.<br>**Why:** Centralizes authentication and role enforcement across all endpoints. |
| `FUNC-PY-013` | `rbac.py` | `player_scope(user)` | SQL Helper | `user` dict | `(sql_clause, params)` | N/A | Returns `'1=1', []` for admin, or `'LOWER(teamName) = LOWER(?)', [team]` for manager.<br>**Why:** Enforces tenant isolation in SQL mutations so managers cannot touch rival players. |
| `FUNC-PY-014` | `rbac.py` | `can_view_squad(...)` | Domain Guard | `user, status, team_name` | `bool` | N/A | Allows view if user is admin, if squad is final, or if manager manages this team. Hides rival draft squads.<br>**Why:** Protects unannounced tactical draft squads from rival managers and fans. |
| `FUNC-PY-015` | `media.py` | `process_and_save_image(...)`| Image Pipeline| `file_storage, kind='avatar'`| Web path string | Disk | Verifies image with Pillow, strips EXIF, resizes via LANCZOS, generates UUID filename, saves JPEG/PNG under `images/uploads/<kind>/`.<br>**Why:** Sanitizes uploads, prevents SVG malware, and normalizes dimensions. |
| `FUNC-PY-016` | `migrations.py` | `apply_migrations(db_path)`| Migration Runner| `db_path` | None | `schema_version`, all | Idempotently executes migrations v1 to v14, tracking progress in `schema_version`.<br>**Why:** Guarantees repeatable, automated schema evolution and trigger installation on any system. |

---

### Backend API Route Handlers (`app.py`)

| Function ID | Route & HTTP Method | Function Name | Role Required | Request Parameters | Success Response | Error Conditions | Primary Purpose & Why It Exists |
|---|---|---|---|---|---|---|---|
| `FUNC-PY-017` | `POST /api/register` | `register()` | Public | `fullname, email, password` | `{'success': true, 'message': '...'}` | 400 (bad format), 409 (duplicate email), 429 (throttled) | Registers public fan account. Forces `role='fan'`.<br>**Why:** Allows self-service onboarding for read-only fans. |
| `FUNC-PY-018` | `POST /api/login` | `login()` | Public | `email, password` | `{'token': ..., 'user': {...}}` | 400 (bad input), 401 (invalid creds or revoked), 429 (throttled) | Authenticates credentials, creates session in `sessions` table, resets throttle counter.<br>**Why:** Standard bearer token issuance. |
| `FUNC-PY-019` | `POST /api/logout` | `logout()` | Authenticated | Bearer header | `{'success': true}` | None (idempotent) | Revokes session by deleting `sessions.tokenHash`.<br>**Why:** Invalidates token on server so stolen tokens cannot be reused. |
| `FUNC-PY-020` | `GET /api/me` | `get_me_profile()` | Authenticated | Bearer header | User object | 401 | Returns current authenticated user record.<br>**Why:** Powers client-side profile displays and state initialization. |
| `FUNC-PY-021` | `PUT /api/me` | `update_me_profile()` | Authenticated | `fullname`, optional `email` | `{'success': true, 'user': {...}}`| 400 (forbidden keys / bad format), 409 (email taken) | Updates personal user profile. Rejects `role`, `teamName`, `status` with 400.<br>**Why:** Enables self-service profile updates while guarding against privilege escalation. |
| `FUNC-PY-022` | `PUT /api/me/password`| `change_password()` | Authenticated | `oldPassword, newPassword` | `{'success': true, 'message': '...'}` | 400 (wrong old pw / invalid new pw) | Changes user password. Verifies current password before writing new PBKDF2 hash.<br>**Why:** Standard credential rotation. |
| `FUNC-PY-023` | `POST /api/me/avatar` | `upload_avatar()` | Authenticated | Multipart `file` | `{'success': true, 'avatarPath': '...'}`| 400 (bad file / >3MB / bad format) | Uploads profile avatar photo via `media.py`. Updates `users.avatarPath`.<br>**Why:** User personalization. |
| `FUNC-PY-024` | `DELETE /api/me/avatar`| `delete_avatar()` | Authenticated | Bearer header | `{'success': true}` | None | Sets `users.avatarPath = NULL`.<br>**Why:** Reverts user avatar to default initials medal. |
| `FUNC-PY-025` | `GET /api/settings` | `get_public_settings()`| Public | None | `{'siteName': ..., 'logoPath': ...}` | None | Returns global platform branding settings from `app_settings`.<br>**Why:** Injects custom branding into public landing and app headers. |
| `FUNC-PY-026` | `PUT /api/admin/settings`| `update_branding_settings()`| Admin | `siteName`, optional `logoPath` | `{'success': true, 'siteName': ...}` | 400 (empty inputs) | Updates site name in `app_settings`. Records audit log.<br>**Why:** Administrator customization of platform identity. |
| `FUNC-PY-027` | `POST /api/admin/settings/logo`| `upload_branding_logo()`| Admin | Multipart `file` | `{'success': true, 'logoPath': ...}` | 400 (bad file / >3MB) | Uploads custom branding logo via `media.py`. Updates `app_settings`.<br>**Why:** Site branding customization. |
| `FUNC-PY-028` | `POST /api/admin/managers/invite`| `invite_manager()` | Admin | `teamName, email` | 201 Created: `{'token': ..., 'inviteUrl': ...}`| 400 (bad email), 404 (team missing), 409 (active mgr or open invite exists) | Generates 3-day cryptographic invitation token. Enforces partial unique constraints.<br>**Why:** Delegation mechanism creating authorized managers. |
| `FUNC-PY-029` | `GET /api/admin/invitations`| `list_invitations()` | Admin | None | List of invitation records | 403 | Returns all invitations with calculated status (`open`, `used`, `revoked`, `expired`).<br>**Why:** Administrator visibility into invitation pipeline. |
| `FUNC-PY-030` | `DELETE /api/admin/invitations/<id>`| `revoke_invitation()`| Admin | `id` in URL | `{'success': true}` | 404 (not found), 409 (already used) | Sets `invitations.revokedAt = datetime('now')`.<br>**Why:** Cancels pending invitations before redemption. |
| `FUNC-PY-031` | `GET /api/invitations/<token>`| `validate_invitation()`| Public | `token` in URL | `{'valid': true, 'teamName': ..., 'email': ...}`| 200 with `valid: false` if expired or revoked | Validates invitation token for manager registration page.<br>**Why:** Pre-flight token verification for invited onboarding. |
| `FUNC-PY-032` | `POST /api/register/manager`| `register_manager()`| Public | `token, fullname, password` | 201 Created: `{'token': ..., 'user': {...}}` | 400 (bad format), 409 (token invalid or used) | Atomically marks invitation used and creates manager user bound to team.<br>**Why:** Formal manager account activation. |
| `FUNC-PY-033` | `GET /api/admin/managers`| `list_managers()` | Admin | None | List of manager user records | 403 | Queries `users WHERE role = 'manager'` with team details.<br>**Why:** Administrator governance over active management staff. |
| `FUNC-PY-034` | `POST /api/admin/managers/<id>/revoke`| `revoke_manager()`| Admin | `id` in URL | `{'success': true}` | 404 (manager not found) | Sets manager `status = 'revoked'` and immediately deletes all sessions for this manager.<br>**Why:** Immediate security lockout of rogue team managers. |
| `FUNC-PY-035` | `POST /api/admin/managers/<id>/reinstate`| `reinstate_manager()`| Admin | `id` in URL | `{'success': true}` | 404 (manager not found) | Sets manager `status = 'active'`.<br>**Why:** Restores suspended manager access. |
| `FUNC-PY-036` | `DELETE /api/admin/managers/<id>`| `delete_manager()` | Admin | `id` in URL | `{'success': true}` | 404 (manager not found) | Nulls `SquadSubmission.submittedBy`, deletes user sessions, deletes manager user record.<br>**Why:** Permanently purges manager account without foreign key crashes. |
| `FUNC-PY-037` | `GET /api/teams` | `list_teams()` | Authenticated | None | JSON array of 11 teams | 401 | Returns all teams from `Team` table ordered alphabetically.<br>**Why:** Primary data source for team directory and dropdown selectors. |
| `FUNC-PY-038` | `POST /api/teams` | `create_team()` | Admin | `teamName, country, ...` | `{'success': true, 'team': {...}}` | 400 (bad input), 409 (duplicate team name) | Inserts new team row into `Team` table. Records audit log.<br>**Why:** Registration of new national cricket boards. |
| `FUNC-PY-039` | `PUT /api/teams/<name>` | `update_team()` | Admin | `name` in URL, editable fields | `{'success': true, 'team': {...}}` | 404 (team not found) | Updates team coach, manager name, crest logo. Canonical name update.<br>**Why:** Team metadata updates. |
| `FUNC-PY-040` | `DELETE /api/teams/<name>`| `delete_team()` | Admin | `name` in URL | `{'success': true}` | 404 (team missing), 409 (blocked by 4 pre-flight checks) | Pre-flight checks: series enrollment, players, manager, invitations. Deletes team.<br>**Why:** Controlled team deletion preventing orphaned records. |
| `FUNC-PY-041` | `POST /api/teams/<name>/flag`| `upload_team_flag()`| Admin | `name` in URL, Multipart `file` | `{'success': true, 'flagPath': '...'}` | 400 (bad format), 404 (team missing) | Uploads team flag via `media.py`. Updates `Team.flagPath`.<br>**Why:** National flag customisation. |
| `FUNC-PY-042` | `GET /api/players` | `list_players()` | Authenticated | Query args: `role, search, team` | JSON array of players with `canEdit` | 401 | Queries `Players` table, filters by params, normalizes batting position, sets `canEdit`.<br>**Why:** Universal player catalogue search and display. |
| `FUNC-PY-043` | `POST /api/players` | `create_player()` | Manager, Admin | `playerName, playerRole, ...` | `{'success': true, 'player': {...}}` | 400 (bad input), 404 (team missing) | Inserts new player. If manager, forces `teamName = user.teamName`. Syncs batting position.<br>**Why:** Player contracting and registration. |
| `FUNC-PY-044` | `PUT /api/players/<pid>` | `update_player()` | Manager, Admin | `pid` in URL, editable fields | `{'success': true, 'player': {...}}` | 400 (bad input), 403 (rival player), 404 (missing) | Updates player attributes using `player_scope`. Ignores manager attempts to reassign team.<br>**Why:** Player attribute maintenance. |
| `FUNC-PY-045` | `DELETE /api/players/<pid>`| `delete_player()` | Manager, Admin | `pid` in URL | `{'success': true}` | 403 (rival player), 404 (missing), 409 (locked in final squad) | Deletes player. Rejects if player is enrolled in a finalized tournament squad.<br>**Why:** Player contract termination. |
| `FUNC-PY-046` | `POST /api/players/<pid>/portrait`| `upload_player_portrait()`| Manager, Admin| `pid` in URL, Multipart `file` | `{'success': true, 'portraitPath': '...'}`| 400 (bad file), 403 (rival player), 404 (missing) | Uploads player portrait via `media.py`. Updates `Players.portraitPath`.<br>**Why:** Player visual profile customization. |
| `FUNC-PY-047` | `GET /api/series` | `list_series()` | Authenticated | None | JSON array of series + teams | 401 | Returns all series with participating teams and squad statuses.<br>**Why:** Tournaments directory display. |
| `FUNC-PY-048` | `POST /api/series` | `create_series()` | Admin | `seriesName, seriesType, teams` | `{'success': true, 'seriesID': ...}` | 400 (<2 distinct teams), 404 (team missing) | Inserts `Series`, inserts rows into `SeriesTeams` and `SquadSubmission` (`status='pending'`).<br>**Why:** Tournament creation and team enrollment. |
| `FUNC-PY-049` | `GET /api/series/<id>`| `get_series_detail()`| Authenticated | `id` in URL | Series detail + teams + `canSelectSquad`| 404 (series missing) | Returns series details. Sets `canSelectSquad=true` only for managing team row.<br>**Why:** Tournament detail and squad status inspection. |
| `FUNC-PY-050` | `PUT /api/series/<id>` | `update_series()` | Admin | `id` in URL, `seriesName, seriesType` | `{'success': true}` | 404 (series missing) | Updates tournament series metadata. Records audit log.<br>**Why:** Tournament title/type updates. |
| `FUNC-PY-051` | `DELETE /api/series/<id>`| `delete_series()` | Admin | `id` in URL | `{'success': true}` | 404 (series missing) | Cascades delete through `SeriesTeams`, `SeriesSquadPlayers`, and `SquadSubmission`.<br>**Why:** Tournament removal. |
| `FUNC-PY-052` | `GET /api/series/<id>/squad/own`| `get_own_squad()` | Manager Only | `id` in URL | Roster, selectedIDs, status | 403 (not enrolled) | Returns team's contracted roster and currently selected player IDs for this series.<br>**Why:** Populates manager's `#squadSelectModal`. |
| `FUNC-PY-053` | `PUT /api/series/<id>/squad/own`| `save_own_squad_draft()`| Manager Only| `id` in URL, `playerIDs` | `{'success': true, 'status': 'draft', ...}`| 400 (>30 / bad IDs), 403 (not enrolled), 409 (final locked) | Saves provisional squad draft (`save_squad(..., final=False)`). Replaces `SeriesSquadPlayers`.<br>**Why:** Intermediate squad drafting. |
| `FUNC-PY-054` | `POST /api/series/<id>/squad/own/submit`| `submit_own_squad_final()`| Manager Only| `id` in URL, `playerIDs` | `{'success': true, 'status': 'final', ...}`| 400 (<11 / bad IDs), 403 (not enrolled), 409 (final locked) | Finalizes squad (`save_squad(..., final=True)`). Sets `status='final'`. Permanently locks.<br>**Why:** Official tournament squad submission. |
| `FUNC-PY-055` | `GET /api/series/<id>/teams/<team>/squad`| `view_series_squad_readonly()`| Authenticated| `id, team` in URL | Squad players array, status | 404 (team missing) | Returns squad roster. Hides draft rosters from rival managers and fans via `can_view_squad`.<br>**Why:** Powers `#squadViewModal` composition analytics. |
| `FUNC-PY-056` | `GET /api/stats/overview`| `stats_overview()` | Authenticated | None | Counts: `teams, players, series, squads` | 401 | Returns high-level entity counts for dashboard cards.<br>**Why:** Powers dashboard summary counters. |
| `FUNC-PY-057` | `POST /api/contact` | `handle_contact()` | Public | `name, email, message` | `{'success': true, 'message': '...'}` | 400 (bad input) | Inserts user feedback into `contact_messages` table.<br>**Why:** Public contact and support channel. |

---

## 8.2 Frontend JavaScript Function Register

### 1. Navigation & Header Engine (`navbar.js`)

| Function ID | Function Name | Trigger / Callers | Key DOM Elements Touched | Primary Purpose & Why It Exists |
|---|---|---|---|---|
| `FUNC-JS-001` | `renderHeader()` | `DOMContentLoaded` | `#app-header`, `#nav-drawer` | Dynamically creates capsule header, injects role-appropriate navigation links, renders user profile capsule or login/register buttons.<br>**Why:** Centralizes navigation across all 11 pages without code duplication. |
| `FUNC-JS-002` | `toggleMobileDrawer()`| `#nav-toggle` click | `#nav-drawer`, `#nav-toggle` | Toggles mobile navigation drawer visibility and aria-expanded attributes.<br>**Why:** Enables responsive navigation on mobile viewports (<768px). |
| `FUNC-JS-003` | `handleLogout()` | Logout link click | `localStorage` | Removes `cricketToken` and `cricketUser`, calls `POST /api/logout`, redirects to `login.html`.<br>**Why:** Clean client session teardown. |

### 2. Session Guard & Utilities (`shell.js`)

| Function ID | Function Name | Trigger / Callers | Key DOM Elements Touched | Primary Purpose & Why It Exists |
|---|---|---|---|---|
| `FUNC-JS-004` | `getUser()` | Page initialization | `localStorage` | Parses and returns `cricketUser` object from storage or `null`.<br>**Why:** Reliable retrieval of authenticated user state. |
| `FUNC-JS-005` | `logout()` | Session expiration | `localStorage` | Clears storage and redirects to `login.html`.<br>**Why:** Client session invalidation. |
| `FUNC-JS-006` | `toast(msg, type)` | Domain actions | `#flash-container` | Mounts temporary notification pill, removes after 3.5 seconds.<br>**Why:** Non-blocking user feedback. |
| `FUNC-JS-007` | `(IIFE Guard)` | Script load | `window.location` | Executes `if (!getUser()) window.location.href = 'landing.html'`.<br>**Why:** Prevents unauthenticated guests from viewing protected HTML pages. |

### 3. Teams Directory Controller (`teams.js`)

| Function ID | Function Name | Trigger / Callers | Key DOM Elements Touched | API Endpoints Called | Primary Purpose & Why It Exists |
|---|---|---|---|---|---|
| `FUNC-JS-008` | `loadTeams()` | `DOMContentLoaded` | `#teams-grid`, `#team-count-label` | `GET /api/teams`, `GET /api/players` | Fetches teams and players concurrently, populates memory caches, calls `renderTeams()`.<br>**Why:** Initializes teams catalogue. |
| `FUNC-JS-009` | `renderTeams()` | `loadTeams`, search input | `#teams-grid` | None | Filters teams by search keyword, sorts alphabetically, renders responsive team cards with crests, flags, and coaches.<br>**Why:** Dynamic DOM grid rendering. |
| `FUNC-JS-010` | `addTeam()` | Form submit | `#addTeamModal`, inputs | `POST /api/teams` | Collects inputs, validates required fields, submits new team to API, updates grid.<br>**Why:** Administrator team creation. |
| `FUNC-JS-011` | `saveEditTeam()` | Form submit | `#editTeamModal`, inputs | `PUT /api/teams/<name>` | Updates team metadata and coach in database.<br>**Why:** Administrator team editing. |
| `FUNC-JS-012` | `confirmDelete()`| Modal button click | `#deleteTeamModal` | `DELETE /api/teams/<name>` | Submits team deletion to backend. Handles 409 pre-flight blockers.<br>**Why:** Safe team deletion. |

### 4. Series & Tournament Squad Engine (`series.js`)

| Function ID | Function Name | Trigger / Callers | Key DOM Elements Touched | API Endpoints Called | Primary Purpose & Why It Exists |
|---|---|---|---|---|---|
| `FUNC-JS-013` | `loadSeries()` | `DOMContentLoaded` | `#series-list-container` | `GET /api/series` | Fetches tournaments, sorts by ID descending, renders tournament cards.<br>**Why:** Series catalogue display. |
| `FUNC-JS-014` | `openSquadSelectModal(...)`| "Select squad" click | `#squadSelectModal`, split pane | `GET /api/series/<id>/squad/own` | Fetches team roster and currently selected player IDs; initializes selection checkboxes, counters, and role tabs.<br>**Why:** Initializes manager squad workbench. |
| `FUNC-JS-015` | `togglePlayerSelection(...)`| Player tile click | Checkboxes, `#ss-count-num` | None | Adds/removes player ID from working set. Enforces 25-player maximum cap. Updates UI counters.<br>**Why:** Client squad selection rule enforcement. |
| `FUNC-JS-016` | `saveSquadDraft()` | "Save Draft" click | `#ss-btn-draft` | `PUT /api/series/<id>/squad/own` | Sends selected player IDs as draft. Updates status badge to Draft.<br>**Why:** Persists working squad selections. |
| `FUNC-JS-017` | `submitFinalSquad()` | "Finalize Squad" click | `#ss-btn-submit` | `POST /api/series/<id>/squad/own/submit` | Validates `>=11` players and `>=1` wicketkeeper. Submits final squad. Locks workbench permanently.<br>**Why:** Formal immutable squad submission. |
| `FUNC-JS-018` | `openSquadViewModal(...)`| "View squad" click | `#squadViewModal`, meter bar | `GET /api/series/<id>/teams/<t>/squad` | Fetches finalized squad roster, builds team tabs, calculates Squad Mix percentages, renders role cards and player cards.<br>**Why:** Squad composition analytics and inspection. |
| `FUNC-JS-019` | `calculateSquadMix(...)`| `openSquadViewModal` | `#sv-seg-*`, `#sv-roles` | None | Computes keeper, batter, all-rounder, and bowler remainder percentages. Sets meter widths.<br>**Why:** Dynamic visualization of squad composition balance. |

---

## 8.3 End-to-End Execution Chains

### Flow Chain 1: Manager Finalizes Tournament Squad
```text
1. UI Event:
   Manager clicks "Finalize Squad" button (#ss-btn-submit) inside #squadSelectModal.
2. Client Validation (series.js:submitFinalSquad):
   - Asserts selected.size >= 11 (Toast if <11: "A minimum of 11 players is required...")
   - Asserts cntWk >= 1 (Toast if 0: "Squad must include at least one wicket-keeper")
3. Network Dispatch:
   fetch('/api/series/67/squad/own/submit', {
       method: 'POST',
       headers: {'Authorization': 'Bearer <token>', 'Content-Type': 'application/json'},
       body: JSON.stringify({playerIDs: ['pk_01', 'pk_02', ...]})
   })
4. Route & Access Gating (app.py:submit_own_squad_final):
   - Intercepted by @access('manager').
   - Validates session token in SQLite sessions table.
   - Binds g.user with role='manager', teamName='Pakistan Cricket Team'.
5. Server Validation (app.py:save_squad):
   - clean_player_ids: verifies no duplicates, valid identifiers, len <= 30.
   - Enforces team ownership: SELECT COUNT(*) FROM Players WHERE teamName=? AND playerID IN (...).
   - Enforces minimum 11 players: len(ids) >= 11.
   - Checks lock state: SELECT status FROM SquadSubmission -> verifies status != 'final'.
6. Database Mutation (write_txn context: BEGIN IMMEDIATE):
   - DELETE FROM SeriesSquadPlayers WHERE seriesID=67 AND teamName='Pakistan Cricket Team'.
   - INSERT INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (67, 'Pakistan Cricket Team', ...).
   - Triggers fire:
       * trg_squad_player_in_team verifies every player belongs to team.
       * trg_squad_not_locked verifies squad was not already locked.
   - INSERT OR REPLACE INTO SquadSubmission (seriesID, teamName, status, submittedBy, updated, finalizedAt)
     VALUES (67, 'Pakistan Cricket Team', 'final', 70, datetime('now'), datetime('now')).
   - INSERT INTO audit_log (action='SQUAD_FINALIZE').
   - INSERT INTO change_log (entity='squads', action='final').
   - COMMIT transaction.
7. HTTP Response:
   Returns HTTP 200 OK: {"success": true, "status": "final", "playerCount": 15, "teamName": "Pakistan Cricket Team"}
8. UI Update (series.js):
   - Closes #squadSelectModal.
   - Displays green success toast: "Squad successfully finalized and locked!"
   - Updates team status badge to "Finalized" (green badge).
   - Changes action button from "Select squad" to disabled "Squad Finalized (Locked)".
```
