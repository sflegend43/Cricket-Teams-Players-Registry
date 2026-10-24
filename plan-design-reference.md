# plan.md — Three-Role RBAC for CricketStats Pro (Fan / Admin / Manager)

Source analysed: `complete-guide.md` (Flask + SQLite, 13 tables, ~59 routes, vanilla JS front end).
Goal: apply every Fan, Admin, Manager and System-level constraint to the existing codebase with the least rewrite and a verifiable result.

---

## 0. Executive Summary

The app today has **two roles** (`admin` / `fan`, stored as `users.isAdmin`). The constraints need **three** (`fan`, `manager`, `admin`) plus five things the codebase does not have at all:

1. **Team-scoped authority** for managers (players and series squads limited to their own team).
2. **Invitation-based manager onboarding**, one active manager per team.
3. **A squad-submission workflow** (request → draft → final) with a **notification inbox**.
4. **Global branding settings** and **image uploads** (user DP, player portrait, team flag, site logo).
5. **Cross-session real-time propagation**. The current `DataSync` (BroadcastChannel/localStorage) only syncs tabs in one browser, not different users.

The plan is delivered in 9 phases. Phases 0–2 harden the foundation (they are prerequisites, not extras). Phases 3–6 deliver role features. Phases 7–8 deliver real-time sync, UI and verification.

---

## 1. Analysis of the Current System

### 1.1 What exists and can be reused

| Area | Current state (from guide) | Reuse |
|---|---|---|
| Auth | `register_user()`, `/api/login`, Bearer token in `users.token`, Werkzeug hashing, `requires_admin` decorator | Keep Bearer scheme; replace token storage and decorators |
| Players | `Players` + `Squad(teamName, playerID)` (team membership lives in `Squad`, not on the player row) | Team ownership = `Squad` row. Needs a uniqueness guarantee |
| Tournaments | `Tournament`, `TournamentTeams`, `TournamentSquad`, wizard, schedule board | Keep; change who fills squads and add lifecycle rules |
| Frontend | Vanilla JS, `authFetch`, `.admin-only` DOM stripping, `DataSync` | Keep pattern; generalise to roles |
| DB | WAL, `foreign_keys=ON`, per-request connection | Keep; add `busy_timeout` and explicit transactions |

### 1.2 Gap analysis (constraint → current → gap)

| ID | Constraint | Current state | Gap |
|---|---|---|---|
| F1 | Fan registers publicly and signs in securely | `/api/register` works but also accepts `adminKey`; plaintext-password fallback exists in `verify_password` | Remove admin escalation path, remove plaintext fallback, add rate limits and session expiry |
| F2 | Fan edits profile + DP | No profile or upload endpoints | New `/api/me*` endpoints and upload pipeline |
| F3 | Fan has global read-only | GETs are public and no mutation is exposed to fans | Make read policy explicit, deny-by-default for everything else |
| A1 | Admin signs in with authorised credentials; edits profile + DP | Admin is created by anyone who knows `CRICKET_ADMIN_2026` (hard-coded fallback) | Admin provisioned out-of-band only |
| A2 | Exclusive site name + logo control | Name hard-coded in 10 HTML files | `app_settings` table, public read, admin write, shared nav/branding script |
| A3 | Create managers (1 per team), list, revoke, remove | Nothing | `invitations` table, partial unique indexes, admin manager console |
| A4 | Full CRUD on players and teams, roles, assignment, portraits, flags | Players: POST/PUT/DELETE exist. Teams: only GET and POST. No images, no reassignment | Add team PUT/DELETE, assignment endpoint, image columns and uploads |
| A5 | Create series, choose teams, manage status upcoming/running/finished | Creation exists. Status is `upcoming/running/completed`; `generate` always sets `running`; no status route | Rename to `finished`, start at `upcoming`, add transition endpoint with guards |
| A6 | Auto-dispatch squad requests to managers of participating teams | Nothing; squads are chosen by admin in the wizard | Notification table, dispatch inside the creation transaction |
| M1 | Manager registers via admin invite, manages profile + DP | Nothing | Invite redemption endpoint + profile endpoints |
| M2 | Add/edit/delete players only in own team; read-only elsewhere | All player writes are admin-only | Scoped authorisation in route **and** query |
| M3 | Read-only team profiles | Teams are readable | Explicitly deny manager writes (including own team) |
| M4 | Manager selects/edits/submits own-team squad; sees only finalised squads of others | `POST /api/tournaments/<name>/squad` is admin-only; no draft/final concept; `GET squad` returns everything | `SquadSubmission` state machine, filtered reads, lock on final |
| M5 | Inbox for admin messages | Nothing | Notification endpoints + inbox page + unread badge |
| S1 | Instant commit, consistency across sessions | SQLite commits per request, but no push to other sessions; client caches (`allTournamentsCache`, `scheduleMatchesCache`) | Outbox `change_log` + SSE, cache invalidation, `no-store` headers |
| S2 | Role-specific visibility on render | Visibility is "everything public" | Server-side filtering per role; UI uses server-provided permissions |
| S3 | RBAC at routing and query level | Only `requires_admin` on ~25 routes; many mutating checks are by convention | Deny-by-default policy registry, scoped queries, DB constraints/triggers |

### 1.3 Existing defects that block or endanger this work

These must be fixed first because the new features depend on them.

| # | Finding | Why it matters here | Fix (phase) |
|---|---|---|---|
| D-1 | `/api/seed` is **unauthenticated** (row 59) | Anyone can re-seed data | Admin-only or CLI-only (P0) |
| D-2 | `/api/dev/reset` drops every table (admin) | One compromised admin session wipes everything | Only when `APP_ENV=dev` (P0) |
| D-3 | Hard-coded `CRICKET_ADMIN_2026` fallback and `adminKey` in signup | Direct privilege escalation, violates A1 | Delete the mechanism (P1) |
| D-4 | `verify_password` falls back to plaintext comparison | Weak "secure sign-in" | Rehash on next login, then remove fallback (P2) |
| D-5 | One `users.token` column per user, stored raw, no expiry | No multi-device sessions, no revocation on manager removal, token leak = permanent access | `sessions` table with hashed tokens + expiry (P1) |
| D-6 | Venues/umpires not seeded; `Matches.venueID` and umpire IDs are `NOT NULL` | Tournament creation crashes on a fresh DB, which blocks A5/A6 | Seed venues/umpires; stop assuming IDs are contiguous `1..N` in `generate_tournament()` (P0) |
| D-7 | Rendering is `innerHTML` templates | Until now only the admin wrote data. Fans and managers will now write names and bios, creating a **stored XSS** path, and tokens live in `localStorage` | Escape helper everywhere + CSP (P7) |
| D-8 | Two creation routes (`POST /api/tournaments`, `POST /api/tournaments/generate`) plus `PUT /tournaments/<name>/teams` | Dispatch (A6) would be missed on some paths | One shared `create_series()` service used by all paths (P5) |
| D-9 | Status vocabulary inconsistent: `Tournament.status` uses `completed`, constraint says `finished`; `Matches.matchStatus` defaults to `upcoming` but schedule routes check `'Scheduled'` | Lifecycle guards would misfire | Normalise (P5) |
| D-10 | `generate` accepts `status` from the client | Client could start a series as `running` and skip the squad phase | Server forces `upcoming` (P5) |
| D-11 | `Squad` allows a player in several teams | A manager of team A could "own" a player that also sits in team B | Unique index on `Squad.playerID` (P1) |
| D-12 | Shared helpers (`authFetch`, `getUser`, `logout`, `showToast`, `customConfirm`) are copy-pasted in `matches.js` and `tournaments.js` | Role logic would diverge across files | Extract `common.js` (P7) |
| D-13 | `/api/signup` duplicates `/api/register` | Two surfaces to secure | Remove alias (P2) |

---

## 2. Target Design

### 2.1 Permission matrix (authoritative)

`R` read, `C/U/D` create/update/delete, `—` denied, `own` = restricted to the actor's own team/record.

| Resource | Fan | Manager | Admin |
|---|---|---|---|
| Own profile + DP | R, U | R, U | R, U |
| Site name / logo | R | R | R, U (exclusive) |
| Manager accounts, invitations | — | — | C, R, revoke, reinstate, D |
| Players | R (all) | R (all), **C/U/D own team only** | C, R, U, D (all) |
| Player assignment (country/team) | — | — | U |
| Player portraits | — | U **own team only** | U |
| Teams (profile, branding, config) | R | **R only (even own team)** | C, R, U, D |
| Team / country flags | R | R | U |
| Series / tournaments | R | R | C, R, U (teams, status), D |
| Series squads | R finalised only | R own (draft + final), **U/submit own**, R finalised of others | R all (incl. status and drafts); no edit |
| Matches, live scoring, ball entry | R | R | C, R, U, D (unchanged from today) |
| Stats, rankings, records, search | R | R | R |
| Notifications | — | R/mark read **own** | system-generated; no direct write |
| Event stream (SSE) | scoped | scoped | scoped |

### 2.2 Decisions and assumptions (change any of these before Phase 1 starts)

The constraints leave some points open. Defaults chosen, in the most literal reading:

| # | Decision | Default |
|---|---|---|
| Q1 | Anonymous browsing? | **No.** All `/api/*` needs login except: login, register, invitation validate, manager-register, public branding. (Fan "must register" implies gated access.) |
| Q2 | Match creation / ball-by-ball scoring? | Constraints are silent, so **stays admin-only**; fans and managers read. |
| Q3 | Can admin edit squads? | **No.** Admin has no squad-edit constraint; admin sees all squads and submission status. |
| Q4 | Can a fan see draft squads? | **No.** Fans and other teams' managers see `final` only. |
| Q5 | Manager player nationality | **Locked to the team's country.** Reassigning country/team is admin-only (per A4). |
| Q6 | Manager portrait upload | Allowed for **own-team players** (part of "profile"). |
| Q7 | Squad size | Exactly **16** (current wizard value), kept in one config constant. |
| Q8 | Squad after "submit" | **Locked.** No reopen path in this plan. |
| Q9 | Series `upcoming → running` precondition | **All participating squads must be `final`**; otherwise blocked with the list of missing teams. |
| Q10 | Team rename | **`teamName` is immutable** (it is the PK referenced by 8 tables). Country, coach, captain, flag are editable. |
| Q11 | Invitation delivery | No mail server exists, so the admin gets a **copyable one-time link**. Invite is **bound to the manager's email**. |
| Q12 | Session transport | Keep Bearer token in `localStorage` for minimal change, now backed by a hashed, expiring `sessions` table. (Cookie sessions + CSRF is an optional later hardening.) |
| Q13 | Who can create admins? | Nobody via the API. A CLI command only. |

### 2.3 Data model changes

All changes ship as ordered, idempotent migrations (see Phase 1). SQLite cannot alter `CHECK` constraints, so `users` and `Tournament` are rebuilt via create-copy-drop-rename inside one transaction.

```sql
-- 1) users: three roles, team binding, status, avatar
CREATE TABLE users_new (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  fullname    TEXT NOT NULL,
  email       TEXT NOT NULL UNIQUE COLLATE NOCASE,
  password    TEXT NOT NULL,
  role        TEXT NOT NULL DEFAULT 'fan' CHECK (role IN ('fan','manager','admin')),
  teamName    TEXT REFERENCES Team(teamName),
  status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','revoked')),
  avatarPath  TEXT,
  created     TEXT DEFAULT (datetime('now')),
  lastLogin   TEXT,
  createdBy   INTEGER REFERENCES users(id),
  CHECK ((role = 'manager' AND teamName IS NOT NULL)
      OR (role <> 'manager' AND teamName IS NULL))
);
-- exactly one ACTIVE manager per team (race-proof, DB-level)
CREATE UNIQUE INDEX uq_one_active_manager_per_team
  ON users(teamName) WHERE role = 'manager' AND status = 'active';
-- data copy: isAdmin=1 -> 'admin', else 'fan'; drop users.token (moved to sessions)

-- 2) sessions (replaces users.token)
CREATE TABLE sessions (
  tokenHash TEXT PRIMARY KEY,                         -- sha256(token); raw token never stored
  userID    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created   TEXT DEFAULT (datetime('now')),
  lastSeen  TEXT,
  expiresAt TEXT NOT NULL,
  userAgent TEXT
);
CREATE INDEX ix_sessions_user ON sessions(userID);

-- 3) invitations (manager onboarding)
CREATE TABLE invitations (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  tokenHash TEXT NOT NULL UNIQUE,
  teamName  TEXT NOT NULL REFERENCES Team(teamName),
  email     TEXT NOT NULL COLLATE NOCASE,
  createdBy INTEGER NOT NULL REFERENCES users(id),
  createdAt TEXT DEFAULT (datetime('now')),
  expiresAt TEXT NOT NULL,
  usedAt    TEXT,
  usedBy    INTEGER REFERENCES users(id),
  revokedAt TEXT
);
-- at most one OPEN invite per team
CREATE UNIQUE INDEX uq_one_open_invite_per_team
  ON invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL;

-- 4) branding
CREATE TABLE app_settings (
  key TEXT PRIMARY KEY, value TEXT, updatedBy INTEGER REFERENCES users(id),
  updated TEXT DEFAULT (datetime('now'))
);                                                     -- keys: siteName, logoPath

-- 5) image columns
ALTER TABLE Players ADD COLUMN portraitPath TEXT;      -- NULL => existing "Players Pics" fallback chain
ALTER TABLE Team    ADD COLUMN flagPath     TEXT;      -- NULL => existing flagcdn lookup

-- 6) one team per player (verify no duplicates first, see Phase 1)
CREATE UNIQUE INDEX uq_player_one_team ON Squad(playerID);

-- 7) squad submissions (request -> draft -> final)
CREATE TABLE SquadSubmission (
  tournamentName TEXT NOT NULL,
  teamName       TEXT NOT NULL,
  status         TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','draft','final')),
  submittedBy    INTEGER REFERENCES users(id),
  updated        TEXT DEFAULT (datetime('now')),
  finalizedAt    TEXT,
  PRIMARY KEY (tournamentName, teamName),
  FOREIGN KEY (tournamentName, teamName)
    REFERENCES TournamentTeams(tournamentName, teamName) ON DELETE CASCADE
);
-- TournamentSquad integrity: a squad member must belong to that team's roster
--   FOREIGN KEY (teamName, playerID) REFERENCES Squad(teamName, playerID)
--   FOREIGN KEY (tournamentName, teamName) REFERENCES TournamentTeams(...)  (via table rebuild)
-- Lock trigger (block INSERT/UPDATE/DELETE on TournamentSquad when its SquadSubmission.status='final').
-- Must tolerate cascade deletes when a Tournament is removed; test this explicitly.

-- 8) notifications
CREATE TABLE notifications (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  recipientID    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  senderID       INTEGER REFERENCES users(id),
  type           TEXT NOT NULL CHECK (type IN ('squad_request','squad_reminder','series_update')),
  title          TEXT NOT NULL,
  body           TEXT NOT NULL,
  tournamentName TEXT REFERENCES Tournament(tournamentName) ON DELETE CASCADE,
  teamName       TEXT,
  isRead         INTEGER NOT NULL DEFAULT 0,
  created        TEXT DEFAULT (datetime('now')),
  readAt         TEXT
);
CREATE UNIQUE INDEX uq_squad_request_once
  ON notifications(recipientID, tournamentName) WHERE type = 'squad_request';
CREATE INDEX ix_notif_inbox ON notifications(recipientID, isRead, created DESC);

-- 9) outbox for real-time propagation
CREATE TABLE change_log (
  seq         INTEGER PRIMARY KEY AUTOINCREMENT,
  entity      TEXT NOT NULL,            -- player | team | tournament | squad | notification | settings | session ...
  entityKey   TEXT,
  action      TEXT NOT NULL,            -- created | updated | deleted
  scopeTeam   TEXT,                     -- visible only to that team's manager + admin
  scopeUserID INTEGER,                  -- visible only to that user (+ none else)
  created     TEXT DEFAULT (datetime('now'))
);

-- 10) lifecycle vocabulary
UPDATE Tournament SET status = 'finished' WHERE status = 'completed';
-- rebuild Tournament with CHECK (status IN ('upcoming','running','finished'))

-- 11) audit trail (admin actions, denied attempts)
CREATE TABLE audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT, userID INTEGER, action TEXT NOT NULL,
  target TEXT, detail TEXT, ip TEXT, created TEXT DEFAULT (datetime('now'))
);
```

### 2.4 API contract

#### New routes

| Area | Method + route | Access | Notes |
|---|---|---|---|
| Auth | `POST /api/register` | public | Always creates `fan`. Body fields `role`, `isAdmin`, `adminKey` are ignored/rejected |
| Auth | `POST /api/login`, `POST /api/logout` | public / any | Logout deletes the session row |
| Auth | `GET /api/invitations/<token>` | public | Validates token; returns team name and masked email only |
| Auth | `POST /api/register/manager` | public + valid invite | `{token, fullname, password}`. Email taken from invite. Consumed atomically |
| Profile | `GET/PUT /api/me` | any | PUT whitelists `fullname` (and `email` with current password). Never accepts role/team/status |
| Profile | `PUT /api/me/password` | any | Needs current password; revokes all other sessions |
| Profile | `POST/DELETE /api/me/avatar` | any | Multipart image |
| Branding | `GET /api/settings` | public | `{siteName, logoUrl}` only |
| Branding | `PUT /api/admin/settings`, `POST /api/admin/settings/logo` | admin | Writes `app_settings` |
| Managers | `GET /api/admin/managers` | admin | Never returns password/token/hash fields |
| Managers | `POST /api/admin/managers/invite` | admin | `{teamName, email}`. 409 if team already has an active manager or open invite |
| Managers | `GET /api/admin/invitations`, `DELETE /api/admin/invitations/<id>` | admin | List / revoke open invites |
| Managers | `POST /api/admin/managers/<id>/revoke`, `/reinstate`; `DELETE /api/admin/managers/<id>` | admin | Revoke = block + kill sessions + free the team slot. Reinstate only if slot is free. Delete = permanent |
| Teams | `PUT /api/teams/<name>`, `DELETE /api/teams/<name>`, `POST /api/teams/<name>/flag` | admin | Delete blocked (409) if referenced by matches/tournaments; otherwise also removes that team's manager access |
| Players | `PUT /api/players/<id>/assignment` | admin | `{teamName, nationality}`. Transactional `Squad` move; blocked if the player is in a `final` squad of a non-finished series |
| Players | `POST /api/players/<id>/portrait` | admin or manager (own team) | Multipart image |
| Tournaments | `PUT /api/tournaments/<name>/status` | admin | `{status}`; guarded transitions (see 2.8) |
| Squads | `GET /api/manager/squad-requests` | manager | Series awaiting this team's squad |
| Squads | `PUT /api/tournaments/<name>/squad/own` | manager | `{playerIDs[16]}` saves draft |
| Squads | `POST /api/tournaments/<name>/squad/own/submit` | manager | Validates and finalises |
| Inbox | `GET /api/notifications`, `GET /api/notifications/unread-count`, `PUT /api/notifications/<id>/read`, `PUT /api/notifications/read-all` | manager | Always filtered by `recipientID = current user` |
| Realtime | `POST /api/events/ticket`, `GET /api/events` (SSE) | any | `EventSource` cannot send an Authorization header, so a 30-second single-use ticket is used |

#### Changed routes (from the guide's inventory)

| Existing route | Change |
|---|---|
| `GET /api/players`, `/by_team`, `/<id>`, `/stats`, `/<id>/career`; `GET /api/teams*`; `GET /api/matches*`; stats/rankings/records/search/venues/umpires | `@access('fan','manager','admin')`: login required (Q1). Player and team payloads gain `portraitUrl` / `flagUrl` and a server-computed `canEdit` flag per player |
| `POST /api/players`, `POST /api/players/add_to_pool` | **Merge into one** `POST /api/players`. Server generates `playerID`. Admin: any team. Manager: team and nationality forced from their assignment |
| `PUT/DELETE /api/players/<id>` | Admin or manager. Manager path runs a scoped query (see 2.5). DELETE also blocked when the player is in any `final` series squad, `PlayingXI`, or `BallByBall` |
| `POST /api/teams` | Admin only. Now accepts a flag |
| `POST /api/tournaments`, `POST /api/tournaments/generate` | Both call `create_series()`. Status is forced to `upcoming`; creates `SquadSubmission(pending)` per team; dispatches notifications in the same transaction |
| `PUT /api/tournaments/<name>/teams` | Admin. Newly added teams also get `SquadSubmission` + notification |
| `GET /api/tournaments/<name>/squad` | Role-filtered (see 2.7) |
| `POST /api/tournaments/<name>/squad` (admin) | **Removed** and replaced by the manager squad routes |
| `PUT /api/matches/<id>/activate` | Additionally requires `Tournament.status = 'running'` |
| `/api/seed` | Admin or CLI only |
| `/api/dev/reset` | Dev environment only |
| `/api/signup` | Removed |
| All existing admin-only routes (matches, balls, tournaments delete, schedule) | Same rule, re-expressed through the new policy decorator |

### 2.5 RBAC enforcement architecture (S3)

Enforcement is layered so that a mistake in one layer is caught by another.

**Layer 1: Routing (deny by default).**
- New `rbac.py` defines `@access(*roles)` (or `@access(public=True)`), which tags the view function.
- A global `@app.before_request` hook resolves the session, rejects revoked/expired users, and **denies any `/api/*` endpoint that has no declared policy**. A forgotten decorator can never silently expose a route.
- Role comes **only from the database row** loaded for the session on every request. It is never read from the request body, a header, or `localStorage`.
- Status codes: `401` no/expired session; `403` authenticated but not allowed; `409` rule conflict; `404` for resources an actor must not learn about (other users' notifications).

**Layer 2: Object scope (queries).**
- Manager mutations never trust a client-supplied team. Scope comes from `g.user.teamName`, and the scope is embedded in the SQL, not checked in Python afterwards:
  ```sql
  UPDATE Players SET playerName=?, playerDOB=?, ...
   WHERE playerID=?
     AND playerID IN (SELECT playerID FROM Squad WHERE teamName=:mgr_team);
  -- rowcount == 0  ->  403/404, nothing changed
  ```
  The same pattern applies to `DELETE`, portrait updates, `TournamentSquad` writes, and notification reads (`WHERE recipientID = :me`).
- Route handlers do not receive a raw connection for scoped work. They call small repository functions that take `actor` and add the scope clause. This keeps "forgot the WHERE" bugs out of handlers.
- Whitelisted field lists per role for every `PUT` (no mass assignment): fan/manager profile → `fullname`; manager player edit → name, DOB, batting/bowling style, role (not nationality, not team).

**Layer 3: Database constraints (defence in depth).**
- Partial unique index: one active manager per team; one open invite per team.
- `CHECK` tying `role='manager'` to a non-null `teamName`.
- Composite FK: a series-squad row must exist in that team's `Squad`.
- Lock trigger once a squad is `final`.
- Unique `Squad.playerID`, so a player cannot belong to two teams.
- Transactions that read-then-write (invite redemption, manager creation, squad submit, series creation) use `BEGIN IMMEDIATE`, so races are resolved by the database, not by timing.

### 2.6 Authentication and sessions (F1, A1, M1)

- **Fan registration:** `POST /api/register` → role fixed to `fan`. Email lower-cased and unique. Password ≥ 10 chars (policy in one function). Hash with Werkzeug (scrypt/pbkdf2, already available).
- **Admin provisioning:** `python manage.py create-admin --email ...` prompts for a password. Optional first-boot bootstrap from `INITIAL_ADMIN_EMAIL/PASSWORD` env vars only if no admin exists. Existing `isAdmin=1` accounts migrate to `role='admin'`.
- **Manager onboarding:** admin creates invite (team + email) → 256-bit random token, only `sha256` stored, 7-day expiry → admin copies link `register-manager.html?token=…` → manager sets name and password → inside one `BEGIN IMMEDIATE` transaction: verify token unused/unrevoked/unexpired, verify email, verify team has no active manager, insert user, mark invite used, create `squad_request` notifications for any open series the team is already in (backfill).
- **Sessions:** random 32-byte token; DB stores `sha256(token)`; 7-day sliding expiry; every request checks `users.status='active'`. Logout, password change, revoke and delete all delete session rows.
- **Brute-force protection:** per-IP and per-email throttling on login, register and invite-redeem (table-backed or `Flask-Limiter`); identical error text for unknown email vs wrong password.
- **Legacy hashes:** on a successful login with a plaintext-stored password, rehash immediately. After the migration window, delete the plaintext fallback.
- **Config:** secrets from environment; `debug=False` outside dev; security headers (`X-Content-Type-Options`, `Referrer-Policy`, `Content-Security-Policy`, `Cache-Control: no-store` on `/api/*`).

### 2.7 Squad and dispatch workflow (A5, A6, M4, M5)

```
Admin creates series (teams T1..Tn)
  └─ one transaction:
       Tournament(status='upcoming')
       TournamentTeams × n
       SquadSubmission(status='pending') × n
       notifications(type='squad_request') → each team's ACTIVE manager (if any)
       change_log rows
  └─ managers see unread badge + inbox message → "Select squad"

Manager of Ti:
  pending ──save──▶ draft ──submit──▶ final (locked)

Rules at submit (server-side, in one transaction):
  - series exists, status = 'upcoming' (or 'running' if the team was added late)
  - Ti is a participant AND the caller's team = Ti
  - exactly SQUAD_SIZE players, no duplicates
  - every playerID is in Squad(teamName = Ti)
  - submission is not already 'final'
```

Edge cases handled explicitly:
- **Team has no manager at creation:** no notification can be sent. When a manager later registers, backfill `squad_request` for every non-finished series that includes their team and where the squad is not final. The partial unique index prevents duplicates.
- **Team added to a series later** (`PUT …/teams`): same dispatch path.
- **Series deleted:** notifications cascade via FK; `SquadSubmission` and `TournamentSquad` cascade.
- **Manager revoked mid-series:** submission stays `pending/draft`; admin sees "no active manager" in the status panel; re-inviting produces backfilled notifications.
- **Player deleted/moved while in a draft:** removed from the draft automatically; blocked if in a `final` squad.

**Squad read visibility** (`GET /api/tournaments/<name>/squad`):

| Caller | Returns |
|---|---|
| Fan | `final` squads only |
| Manager | own team (any status) + other teams' `final` only |
| Admin | all teams with status (pending/draft/final) and `submittedAt` |

### 2.8 Tournament lifecycle (A5)

```
upcoming ──(all squads final)──▶ running ──(no live matches)──▶ finished
```

- `finished` is terminal.
- Teams may be added while `upcoming` or `running`; removal only if the team has played no match (existing rule).
- Start is blocked with a precise message listing teams whose squads are not `final` (Q9).
- Finish is blocked while any match is `live`; unfinished scheduled fixtures return a warning the admin must confirm.
- `PUT /api/matches/<id>/activate` requires the series to be `running`.
- Every transition writes `audit_log` and `change_log`.
- Normalise `Matches.matchStatus` vocabulary at the same time (D-9).

### 2.9 Real-time sync and visibility (S1, S2)

**Principle:** commit first, then notify. Every mutating handler writes its `change_log` row **in the same transaction** as the data change, so nothing is announced that was not committed, and nothing is committed unannounced.

- **Transport:** Server-Sent Events at `GET /api/events` (one-way, auto-reconnect, `Last-Event-ID` resume). A loop reads `change_log WHERE seq > :last` every ~1 s and emits only rows the caller may see:
  - `scopeUserID = me`, **or**
  - `scopeTeam = my team` (managers) / any (admin), **or**
  - both scopes NULL (public entity change).
  Squad drafts and notifications therefore never reach unauthorised sessions.
- **Payload is a hint, not data:** `{entity, key, action, seq}`. The client **refetches through the normal RBAC-guarded API**, so the SSE channel cannot leak anything the REST layer would not.
- **Client:** bridge SSE into the existing `DataSync` event names so current pages need minimal change; add `DataSync.on('players', loadPlayers)` style subscriptions per page. Invalidate `allTournamentsCache` / `scheduleMatchesCache` on events. On reconnect, do a full refetch. If SSE is unavailable, fall back to polling `GET /api/changes?since=` every 5 s.
- **Session events:** revoke/remove emits `session_revoked` to that user (client logs out immediately); the next REST call returns `401` anyway.
- **Housekeeping:** prune `change_log` older than 24 h.
- **Scale note:** SQLite + threaded Flask is fine for this app's size. If moving to multiple processes, the outbox design already works across processes (it is DB-polled, not in-memory).

### 2.10 Image uploads (F2, A1, A2, A4, M1, M2)

| Kind | Who | Stored at | Column | Output size |
|---|---|---|---|---|
| User DP | self (all roles) | `uploads/avatars/` | `users.avatarPath` | 512×512 |
| Player portrait | admin; manager for own-team players | `uploads/players/` | `Players.portraitPath` | 600×800 max |
| Team / country flag | admin | `uploads/flags/` | `Team.flagPath` | 320 px wide |
| Site logo | admin | `uploads/branding/` | `app_settings.logoPath` | 512 px max side |

Pipeline (one shared function): enforce `MAX_CONTENT_LENGTH` (e.g. 3 MB) → accept PNG/JPEG/WebP only (**no SVG upload**, since SVG can carry script) → validate by content with Pillow (`Image.open().verify()`), never by extension → strip EXIF, resize, **re-encode** → save as `uuid4().ext` → store relative path → delete the old file **after** the DB commit → serve via a dedicated `/uploads/<kind>/<file>` route using `send_from_directory` with `nosniff`. Add `Pillow` to `requirements.txt`. Existing `Players Pics/{Name}.png → {Name} crop.png → dummy.png` chain stays as the fallback when `portraitPath` is NULL.

### 2.11 Frontend design

- **`common.js`** (new, loaded first on every page): single `authFetch`, `getUser`, `logout`, `showToast`, `customConfirm`, `esc()` HTML escaper, `Auth.can(action, obj)` (cosmetic only), SSE/`DataSync` bootstrap. Remove the duplicates from `matches.js` and `tournaments.js`.
- **`nav.js`** (new): renders the two-tier navbar, branding (site name/logo from `GET /api/settings`), and the role-aware items, so links are not duplicated in 10 HTML files.

  | Role | Extra nav |
  |---|---|
  | Fan | Profile |
  | Manager | Profile, **My Team**, **Inbox** (bell with unread count) |
  | Admin | Profile, **Admin Console** (managers, branding) |
- **New pages:** `profile.html`, `register-manager.html`, `inbox.html` (manager), `admin.html` (managers table with revoke/reinstate/remove, invite dialog with copy-link, branding form, squad-status panel).
- **Changed pages:**
  - `signup.html` / `auth.js`: remove the admin key field; post-login redirect by role.
  - `players.html` / `players.js`: add/edit/delete buttons shown per card from the server's `canEdit`; manager add-modal has no team or nationality input; portrait upload control.
  - `teams.html` / `teams.js`: add/edit/delete and flag upload for admin only; managers get no edit controls even on their own team.
  - `tournaments.html` / `tournaments.js`: remove the admin squad-selection step from the wizard; add a squad-status column (pending/draft/final); admin status controls (Start / Finish); manager "Select Squad" action opening the 16-player picker restricted to own roster; read-only squad viewer for finalised squads.
  - All pages: replace `.admin-only` removal with `data-roles="admin manager"` handling; escape every interpolated string.
- **UI is never a security boundary.** Hidden buttons are a convenience; every action is re-authorised on the server.

---

## 3. Implementation Phases

Each phase ends with a green test run and a working app. Do not start the next phase before its exit criteria pass.

### Phase 0 — Safety net and blockers (≈ 0.5–1 day)
- [ ] Back up `cricket_stats.db`; add `backup_db.py`.
- [ ] Add pytest scaffolding: temp-DB fixture, Flask test client, helper to create admin / manager A / manager B / fan.
- [ ] Characterisation tests for current admin and fan behaviour so regressions are visible.
- [ ] Seed venues and umpires in `seed_data.py` and `/api/seed` (D-6); change `generate_tournament()` to use real venue/umpire IDs rather than `(i % n) + 1`.
- [ ] Gate `/api/seed` (admin/CLI) and `/api/dev/reset` (`APP_ENV=dev`) (D-1, D-2).
- **Exit:** fresh DB → seed → create series works end-to-end; seed/reset are not publicly callable.

### Phase 1 — RBAC foundation and schema (≈ 2 days)
- [ ] Add `schema_version` table and an ordered `MIGRATIONS` list in `migrations.py`; `init_db()` runs pending ones; each migration is transactional and idempotent.
- [ ] Migrate `users` (role/teamName/status/avatarPath), create `sessions`, `invitations`, `app_settings`, `audit_log`, `change_log`, `notifications`, `SquadSubmission`.
- [ ] Pre-check duplicates in `Squad.playerID`, then add `uq_player_one_team`.
- [ ] Add composite FKs and lock trigger on `TournamentSquad`; backfill `SquadSubmission(final)` for all existing tournaments so legacy data keeps working.
- [ ] Normalise `Tournament.status` (`completed` → `finished`) and add the CHECK.
- [ ] Create `rbac.py`: `@access`, `before_request` resolver, deny-by-default, scope helpers, audit helper.
- [ ] Tag **every** existing route with `@access(...)` per section 2.4. Replace `requires_admin`.
- [ ] Remove `adminKey`, `CRICKET_ADMIN_2026`, `_resolve_registration_role` (D-3).
- [ ] `manage.py create-admin`.
- **Exit:** a test enumerates `app.url_map` and fails if any `/api` route lacks a policy; permission-matrix test passes for existing routes; migrated DB opens with all prior data intact.

### Phase 2 — Authentication, sessions, profiles (≈ 2 days) — F1, F2, A1, M1(partial)
- [ ] Sessions table in use; hashed tokens; expiry; logout; revoke-on-status-change.
- [ ] Login throttling; password policy; rehash legacy plaintext; then remove plaintext fallback (D-4); remove `/api/signup` (D-13).
- [ ] `GET/PUT /api/me`, `PUT /api/me/password`.
- [ ] Shared upload pipeline (2.10) and `POST/DELETE /api/me/avatar`; `/uploads/...` route.
- [ ] Never serialise `password`, `tokenHash` or session fields anywhere (central `public_user()` serializer).
- **Exit:** fan can register, sign in, edit profile, upload/replace DP; no request can set `role`; old tokens stop working after logout/password change.

### Phase 3 — Admin capabilities (≈ 3 days) — A1–A4
- [ ] Branding: `GET /api/settings`, `PUT /api/admin/settings`, logo upload.
- [ ] Manager console APIs: invite, list, revoke, reinstate, delete, list/revoke invitations.
- [ ] Teams: `PUT`, `DELETE`, flag upload; `teamName` immutable.
- [ ] Players: unified `POST /api/players`; admin `PUT/DELETE`; `PUT …/assignment`; portrait upload; DELETE reference checks.
- [ ] Audit log entries for all of the above.
- **Exit:** admin can do every A2–A4 action through the API; every non-admin gets 403; one-manager-per-team enforced even under concurrent requests.

### Phase 4 — Manager capabilities (≈ 3 days) — M1–M3
- [ ] `GET /api/invitations/<token>` and `POST /api/register/manager` with the atomic redemption transaction.
- [ ] Manager scoped player CRUD via repository functions with embedded team scope; team and nationality forced server-side.
- [ ] Manager portrait upload for own-team players.
- [ ] Teams stay read-only for managers (explicit tests, including own team).
- **Exit:** manager A can create/edit/delete only team-A players; every attempt against team B (by ID, by body field, by crafted URL) fails with no data change.

### Phase 5 — Series lifecycle, squads, dispatch (≈ 3–4 days) — A5, A6, M4
- [ ] Extract `create_series()` and use it from `POST /api/tournaments`, `POST /api/tournaments/generate`, and `PUT …/teams` (D-8). Force `status='upcoming'` (D-10).
- [ ] Create `SquadSubmission` rows and dispatch `squad_request` notifications in the same transaction; backfill on manager registration.
- [ ] Manager squad routes (draft save, submit) with the validation list in 2.7; remove the old admin squad POST.
- [ ] Role-filtered `GET …/squad` (2.7 table); admin status panel data.
- [ ] `PUT /api/tournaments/<name>/status` with guarded transitions; `activate` requires `running`.
- [ ] Notification endpoints (list, unread count, mark read, mark all).
- **Exit:** create a series with 4 teams → 4 managers get exactly one notification each; squads move pending → draft → final; other teams' drafts are invisible; series cannot start until all squads are final.

### Phase 6 — Real-time propagation (≈ 2 days) — S1, S2
- [ ] Write `change_log` rows from every mutating handler inside its transaction (a single `record_change()` helper).
- [ ] SSE endpoint with ticket auth, per-role scope filtering, heartbeat, resume; polling fallback endpoint.
- [ ] `busy_timeout`, `BEGIN IMMEDIATE` on read-then-write paths; `Cache-Control: no-store` on `/api/*`.
- **Exit:** two browsers (manager + admin) see each other's changes within ~1–2 s without refresh; a fan session never receives draft-squad or notification events.

### Phase 7 — Frontend (≈ 4 days) — all UI items
- [ ] `common.js`, `nav.js`; remove duplicated helpers (D-12).
- [ ] Escape all interpolated user-controlled strings; add CSP (D-7).
- [ ] New pages: profile, register-manager, inbox, admin console.
- [ ] Update players, teams, tournaments, signup/login pages per 2.11.
- [ ] Wire SSE → `DataSync`; invalidate caches; unread badge.
- [ ] Remove the `tournaments.js` squad wizard steps that assume admin selects squads; add manager squad picker.
- **Exit:** manual walkthrough of each persona (below) passes; no console errors.

### Phase 8 — Hardening, verification, documentation (≈ 2 days)
- [ ] Full automated suite (section 4) green; manual security checklist done.
- [ ] Update `complete-guide.md` (roles, routes, schema, rules) so it stops describing a two-role system.
- [ ] Remove plaintext-password fallback permanently if not already.
- [ ] Final migration rehearsal on a copy of production data.

---

## 4. Test Plan

### 4.1 Automated

1. **Policy coverage test:** iterate `app.url_map`; fail if any `/api` endpoint lacks `@access`.
2. **Permission matrix test (parametrised):** for each route × {anonymous, fan, manager A, manager B, admin} assert the expected status (`401/403/2xx`) from a single table that mirrors section 2.1/2.4.
3. **Escalation attempts:**
   - register with `role: 'admin'`, `isAdmin: 1`, `adminKey: ...` → fan only.
   - `PUT /api/me` with `role`, `teamName`, `status` → ignored.
   - manager edits another team's player by ID, by changing `teamName` in the body, via assignment route → no change.
4. **Manager isolation:** A cannot read B's draft squad; A cannot submit for B; A cannot submit players outside A's roster; submission after `final` fails; duplicate players rejected; wrong count rejected.
5. **Invitations:** reuse, expiry, revoked, wrong email, second invite for same team, redeem race (two concurrent requests → exactly one succeeds).
6. **Revocation:** revoked manager's existing token returns 401 on the next request; SSE connection receives `session_revoked`.
7. **Dispatch:** exactly one `squad_request` per active manager per series across `generate`, `POST /tournaments`, and `PUT …/teams`; no duplicate on retry; backfill after late manager registration; cascade on series delete.
8. **Lifecycle:** cannot start with non-final squads; cannot revert `finished`; cannot finish with a live match; `activate` blocked unless `running`.
9. **Uploads:** valid PNG/JPEG/WebP accepted; renamed `.php`/`.html` rejected; oversize rejected; SVG rejected; EXIF stripped; old file removed after replacement; path traversal in filename impossible.
10. **Auth:** wrong password and unknown email give identical responses; throttling triggers; legacy plaintext user gets rehashed on login; password change invalidates other sessions.
11. **Real-time:** with two test clients, a manager's squad save appears in the admin stream and not in the fan stream; every event refetch returns only role-permitted data.
12. **Data leakage:** no response from any endpoint contains `password`, `tokenHash` or session ids.
13. **Trigger/cascade:** deleting a series with `final` squads succeeds despite the lock trigger.

### 4.2 Manual persona walkthroughs

- **Fan:** register → login → edit name → upload DP → browse players/teams/series/finalised squads → confirm no write controls and direct API write attempts return 403.
- **Admin:** login → change site name/logo (visible to other sessions after refresh/push) → create manager invite for Team X → create a second invite for Team X (expect refusal) → CRUD a team and flag → CRUD a player + portrait + reassign → create a series → watch squad statuses change live → start series → finish series.
- **Manager:** open invite link → register → see inbox message → open squad picker (only own roster) → save draft → submit → confirm lock → confirm other teams' drafts invisible, finalised squads visible → add/edit/delete own player, try another team's player (blocked).

---

## 5. Traceability Matrix

| ID | Constraint | Implemented by | Verified by |
|---|---|---|---|
| F1 | Register, sign in securely | P1 sessions, P2 auth hardening | Tests 3, 10 |
| F2 | Profile + DP | P2 `/api/me*`, upload pipeline | Tests 9, manual Fan |
| F3 | Global read-only | P1 policy registry, 2.1 matrix | Tests 1, 2 |
| A1 | Admin credentials, profile, DP | P1 `manage.py create-admin`, P2 | Tests 3, 10 |
| A2 | Exclusive site name/logo | P3 branding | Test 2, manual Admin |
| A3 | Manager accounts, 1/team, list, revoke, remove | P3 invitations + partial unique indexes | Tests 5, 6 |
| A4 | Player/team CRUD, roles, assignment, images | P3 | Tests 2, 9 |
| A5 | Series create, teams, lifecycle | P5 `create_series()`, status route | Test 8 |
| A6 | Automated dispatch to participating managers | P5 same-transaction notifications | Test 7 |
| M1 | Invite registration, profile, DP | P4 redemption, P2 | Tests 5, 9 |
| M2 | Own-team player CRUD only | P4 scoped repository + DB scope | Tests 3, 4 |
| M3 | Team read-only | P1/P4 policy | Test 2 |
| M4 | Own squad; others' finalised read-only | P5 `SquadSubmission`, filtered GET | Test 4 |
| M5 | Inbox | P5 notifications, P7 inbox | Tests 7, manual Manager |
| S1 | Instant commit, cross-session consistency | P6 outbox + SSE, transactions | Test 11 |
| S2 | Role-aware rendering | P5 filtered reads, P6 scoped events, P7 UI | Tests 11, 12 |
| S3 | RBAC at routing and query level | P1 deny-by-default, 2.5 layers | Tests 1–4, 13 |

---

## 6. Migration and Rollout

1. Back up the DB; run migrations on a **copy** first and diff row counts for every table.
2. Mapping: `isAdmin=1 → admin`, `isAdmin=0 → fan`; existing tokens are invalidated (users sign in again, which also triggers legacy rehash).
3. Existing tournaments: `SquadSubmission(final)` backfilled from existing `TournamentSquad`; status `completed → finished`; `running` series continue unchanged.
4. Existing teams have no managers; the admin invites them after rollout (no notifications are lost, since backfill runs at registration).
5. Deploy order: schema → backend (Phases 1–6) → frontend (Phase 7). Phases 1–2 can ship alone as a security release (they remove the admin-key escalation and the open `/api/seed`).
6. Rollback: restore the pre-migration DB backup. Migrations are forward-only, so the backup is the rollback path.

---

## 7. Risks and Open Items

| Risk | Mitigation |
|---|---|
| SQLite table rebuilds with foreign keys on | Run rebuilds with `PRAGMA foreign_keys=OFF` inside the migration, then `PRAGMA foreign_key_check` before commit |
| Lock trigger interferes with cascade deletes | Explicit test (Test 13); make the trigger skip when the parent tournament is being removed |
| SSE holds one server thread per connection | Fine at this scale (`threaded=True`); use `gunicorn --worker-class gthread` or `gevent` if load grows |
| Bearer token in `localStorage` + XSS | Mandatory escaping and CSP in Phase 7; evaluate HttpOnly cookie sessions + CSRF token as follow-up |
| Constraints are silent on match scoring | Kept admin-only (Q2); revisit if managers should score their own matches |
| No email delivery for invites | Copyable link now; SMTP integration is a later enhancement |
| Guide line counts disagree (4407 vs 4631 lines) | Treat line numbers in the guide as approximate; locate code by function/route name |

**Optional follow-ups (not required by the constraints):** restrict the match Playing XI picker to the `final` series squad; squad deadlines and reminder notifications (`squad_reminder` type is already reserved); admin "reopen squad" action; admin dispatch log; cookie-based sessions.

---

## 8. Estimated Effort

| Phase | Days |
|---|---|
| 0 Safety net | 0.5–1 |
| 1 RBAC foundation | 2 |
| 2 Auth & profiles | 2 |
| 3 Admin | 3 |
| 4 Manager | 3 |
| 5 Series, squads, dispatch | 3–4 |
| 6 Real-time | 2 |
| 7 Frontend | 4 |
| 8 Hardening & docs | 2 |
| **Total** | **≈ 21–23 working days (one developer)** |
