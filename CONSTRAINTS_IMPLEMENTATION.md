# Comprehensive Constraints Implementation & Architecture Guide

> **System**: CricketStats Pro — Three-Role RBAC (Fan / Manager / Admin)  
> **Source Documents**: `plan-design-reference.md`, `detailed.md`, `complete-guide.md`, `plan (2).md`  
> **Runtime**: Python 3 / Flask, SQLite (WAL mode, Foreign Keys ON, Busy Timeout 5000ms), Vanilla JavaScript ES6+  
> **Authoritative RBAC Core**: [`rbac.py`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/rbac.py), [`app.py`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py), [`migrations.py`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/migrations.py)

---

## Table of Contents

1. [Architectural Overview & Security Invariants](#1-architectural-overview--security-invariants)
2. [Database Schema Constraints & Integrity Triggers](#2-database-schema-constraints--integrity-triggers)
3. [Core Security Constraints Implementation (Code & Explanations)](#3-core-security-constraints-implementation)
   - [Fan Constraints (F1 – F3)](#fan-constraints-f1--f3)
   - [Admin Constraints (A1 – A6)](#admin-constraints-a1--a6)
   - [Manager Constraints (M1 – M5)](#manager-constraints-m1--m5)
   - [System-Level Constraints (S1 – S3)](#system-level-constraints-s1--s3)
   - [Section 8 & 8.1 Rule: Squad Selector Access Control](#section-8--81-rule-squad-selector-access-control)
4. [Complete Backend & Frontend Linkage Matrix](#4-complete-backend--frontend-linkage-matrix)
   - [Authentication & Session Flow](#41-authentication--session-flow)
   - [User Profile & DP Management](#42-user-profile--dp-management)
   - [Site Branding & Global Settings](#43-site-branding--global-settings)
   - [Manager Administration & Invitation Engine](#44-manager-administration--invitation-engine)
   - [Team Management & National Branding](#45-team-management--national-branding)
   - [Player Management, Scoped CRUD & Assignments](#46-player-management-scoped-crud--assignments)
   - [Series, Tournament Setup & Status Lifecycle](#47-series-tournament-setup--status-lifecycle)
   - [Squad Submission State Machine](#48-squad-submission-state-machine)
   - [Notifications Inbox Engine](#49-notifications-inbox-engine)
   - [Real-Time Outbox & Event Streaming (SSE)](#410-real-time-outbox--event-streaming-sse)

---

## 1. Architectural Overview & Security Invariants

The application enforces a **4-layer defense-in-depth security model**:

```
[Layer 1: Routing & Policy Registry]
  - Every /api/ endpoint MUST declare an explicit @access(*roles, public=False) policy.
  - No empty roles allowed unless public=True.
  - assert_rbac_policies(app) asserts at startup that NO write route (POST/PUT/PATCH/DELETE)
    is public, except explicitly allowlisted endpoints: register, login, register_manager, handle_contact.
  - If a route lacks @access, setup_rbac denies it with 403 Forbidden (Deny-by-Default).
  - Unknown endpoints return 404 cleanly without masking by deny-by-default.

[Layer 2: Token Hashing & Session Resolution]
  - Bearer tokens are NEVER stored in plaintext. Stored as sha256(raw_token) in sessions table.
  - Expired (>7 days) or revoked user sessions are pruned automatically.
  - Sliding expiry: sessions are touched and extended by 7 days only when lastSeen < datetime('now', '-1 hour')
    to prevent write contention and lock thrashing.

[Layer 3: Scoped Query & Authority Validation in Python]
  - Role is NEVER trusted from request payload, headers, or localStorage.
  - Role and teamName are derived strictly from the verified DB session row on g.user.
  - SQL Scoping: Managers can only mutate players where player_scope(g.user) matches in the SQL query:
    UPDATE/DELETE ... WHERE playerID = ? AND teamName = ? COLLATE NOCASE
  - Managers cannot reassign a player's team or nationality.
  - Admins can manage all teams, players, and series, but cannot write squads (Manager-only).

[Layer 4: Relational DB-Level Guarantees & Triggers (SQLite)]
  - PRAGMA foreign_keys = ON; PRAGMA busy_timeout = 5000;
  - All write transactions execute inside write_txn() using BEGIN IMMEDIATE.
  - Partial Unique Index: Exactly 1 active manager per team (uq_one_active_manager_per_team).
  - Partial Unique Index: At most 1 open invitation per team (uq_one_open_invite_per_team).
  - CHECK constraints: role IN ('fan', 'manager', 'admin') with manager team binding.
  - DB Triggers enforce series status transitions, terminal states, and prevent invalid/locked squad inserts.
```

---

## 2. Database Schema Constraints & Integrity Triggers

Schema migrations are strictly versioned, atomic, and idempotent via [`migrations.py`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/migrations.py).

### 2.1 Users Table & Role Hierarchy (Migration 1)
```sql
CREATE TABLE users (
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

-- Exactly one ACTIVE manager per team
CREATE UNIQUE INDEX IF NOT EXISTS uq_one_active_manager_per_team
    ON users(teamName) WHERE role = 'manager' AND status = 'active';
```

### 2.2 Sessions Table (Migration 2)
```sql
CREATE TABLE sessions (
    tokenHash TEXT PRIMARY KEY,
    userID    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created   TEXT DEFAULT (datetime('now')),
    lastSeen  TEXT DEFAULT (datetime('now')),
    expiresAt TEXT NOT NULL,
    userAgent TEXT
);
CREATE INDEX IF NOT EXISTS ix_sessions_user ON sessions(userID);
```

### 2.3 Invitations Table (Migration 3)
```sql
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
CREATE UNIQUE INDEX IF NOT EXISTS uq_one_open_invite_per_team
    ON invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL;
```

### 2.4 Squad Submission & Series Lifecycle Triggers (Migration 6 & 11)
```sql
CREATE TABLE SquadSubmission (
    seriesID    INTEGER NOT NULL REFERENCES Series(seriesID) ON DELETE CASCADE,
    teamName    TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
    status      TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','draft','final')),
    submittedBy INTEGER REFERENCES users(id),
    updated     TEXT DEFAULT (datetime('now')),
    finalizedAt TEXT,
    PRIMARY KEY (seriesID, teamName)
);

-- Triggers for canonical lowercase status & transitions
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

-- DB-level squad integrity guards
CREATE TRIGGER IF NOT EXISTS trg_squad_player_in_team
BEFORE INSERT ON SeriesSquadPlayers
WHEN NOT EXISTS (SELECT 1 FROM Players
                 WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE)
BEGIN SELECT RAISE(ABORT,'player does not belong to this team'); END;

CREATE TRIGGER IF NOT EXISTS trg_squad_not_locked
BEFORE INSERT ON SeriesSquadPlayers
WHEN EXISTS (SELECT 1 FROM SquadSubmission
             WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE
               AND status = 'final')
BEGIN SELECT RAISE(ABORT,'squad is final and locked'); END;
```

### 2.6 Players Table & Schema Simplification (Migration 12)
```sql
-- Migration 12 removes deprecated statistics counters (matchesPlayed, runsScored, wicketsTaken)
-- leaving the table focused exclusively on identity, roles, styles, and team affiliations.
ALTER TABLE Players DROP COLUMN matchesPlayed;
ALTER TABLE Players DROP COLUMN runsScored;
ALTER TABLE Players DROP COLUMN wicketsTaken;
```

---

## 3. Core Security Constraints Implementation

### Fan Constraints (F1 – F3)
- **Constraint F1 (Registration)**: Fan registration strictly forces `role = 'fan'`, `teamName = NULL`. Escalation attempts via request body (`isAdmin`, `adminKey`, `role`) are ignored.
- **Constraint F2 (Profile)**: Fans can update `fullname` and `email`, but attempts to submit `role`, `teamName`, or `status` are rejected with HTTP 400 Bad Request.
- **Constraint F3 (Global Read-Only)**: Mutating endpoints (`POST`, `PUT`, `DELETE` on `/api/players`, `/api/teams`, `/api/series`, squads, and admin APIs) reject Fans with HTTP 403 Forbidden.

### Admin Constraints (A1 – A6)
- **Constraint A1 (Role Isolation)**: Admins cannot be created via public registration.
- **Constraint A2 (Branding)**: Site name validation requires non-empty text (max 60 characters).
- **Constraint A3 (Manager Slots & Stale Invites)**: Exactly one active manager per team. If an expired invitation exists for a team, creating a new invitation automatically revokes the stale invitation in the same atomic transaction.
- **Constraint A4 (Cascade & FK Nulling)**: Deleting a manager nulls foreign key references (`invitations.usedBy`, `SquadSubmission.submittedBy`, `users.createdBy`, `notifications.senderID`) and deletes sessions before removing the user row, preventing SQLite FK constraint crashes.
- **Constraint A5 (Series Lifecycle Machine)**: Status transitions follow `upcoming -> running -> finished` exclusively. Transitioning to `running` requires at least 2 teams and requires all enrolled teams to have `SquadSubmission.status = 'final'`.
- **Constraint A6 (Automated Notification Dispatch)**: Creating or enrolling teams in a series automatically inserts a `squad_request` notification for active team managers and logs scoped events to `change_log`.

### Manager Constraints (M1 – M5)
- **Constraint M1 (Invitation Redemption)**: Manager registration requires an active, unexpired, unrevoked invitation token. Token consumption is atomic; conflicts yield 409. Any existing upcoming series for the team have squad request notifications backfilled immediately upon registration.
- **Constraint M2 (Scoped Player Mutation)**: Managers can only add, update, or delete players belonging to their assigned team (`player_scope(g.user)`). Modifying or deleting players of rival teams yields 403.
- **Constraint M3 (Immutable Team & National Assignment)**: When a manager updates a player, `teamName`, `country`, and `playerNationality` fields are stripped from the update payload.
- **Constraint M4 (Squad Selection Machine)**: Managers save drafts via `PUT /api/series/<id>/squad/own` and finalize squads via `POST /api/series/<id>/squad/own/submit` (requiring at least 11 players). All players must belong to the manager's team. Once finalized, squads are locked against edits (HTTP 409 Conflict).
- **Constraint M5 (Private Notifications Inbox)**: Notifications are scoped strictly to `recipientID = g.user['id']`.

### System-Level Constraints (S1 – S3)
- **Constraint S1 (Atomic Outbox Sync)**: Every data mutation handler invokes `record_change(conn, entity, key, action, scope_team, scope_user_id)` inside its `write_txn()`.
- **Constraint S2 (Visibility Scoping)**:
  - Draft squads are private: rival managers and Fans cannot view draft rosters (returned as empty until `final`).
  - Draft squad events in `change_log` carry `scopeTeam`, ensuring rival managers polling `/api/changes` or connected to SSE do not receive draft events.
- **Constraint S3 (Deny-by-Default & Startup Policy Assertion)**:
  - Every API endpoint requires an explicit `@access` policy.
  - Startup verification (`assert_rbac_policies(app)`) verifies that mutating methods (`POST`, `PUT`, `PATCH`, `DELETE`) are never registered as `public=True` unless explicitly allowlisted (`register`, `login`, `register_manager`, `handle_contact`).

### Section 8 & 8.1 Rule: Squad Selector Access Control
- **Hard UI Rule**: The **Select Squad** / **Edit Squad** button is rendered **only** when `t.canSelectSquad === true` from the server response:
  - Caller role must be `'manager'`.
  - Team must match caller's assigned team (`g.user['teamName']`).
  - Series status must be `'upcoming'`.
  - Squad submission status must not be `'final'`.
- **Admins and Fans are NEVER shown the Select Squad button** anywhere in the application. They have read-only access to view confirmed squads.

---

## 4. Complete Backend & Frontend Linkage Matrix

### 4.1 Authentication & Session Flow

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `POST /api/register` | `public=True` | [`register()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L93) | [`auth.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/auth.js) | JSON: `{fullname, email, password}` | 200/201. Always creates `fan`. Escalation attempts rejected. |
| `POST /api/login` | `public=True` | [`login()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L128) | [`auth.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/auth.js) | JSON: `{email, password}` | 200 OK + Bearer token. Rate-limited. Session saved to DB. |
| `POST /api/logout` | `'fan', 'manager', 'admin'` | [`logout()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L162) | [`navbar.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/navbar.js) | Header: `Authorization: Bearer <token>` | 200 OK. Session revoked from DB. Client clears storage. |

### 4.2 User Profile & DP Management

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/me` | `'fan', 'manager', 'admin'` | [`get_me_profile()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L170) | [`navbar.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/navbar.js) | Header: `Bearer <token>` | 200 OK sanitized user object. |
| `PUT /api/me` | `'fan', 'manager', 'admin'` | [`update_me_profile()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L176) | Profile Modal | JSON: `{fullname, email}` | 200 OK. Rejects `role`, `teamName`, `status` with 400. |
| `PUT /api/me/password` | `'fan', 'manager', 'admin'` | [`change_password()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L198) | Password Modal | JSON: `{currentPassword, newPassword}` | 200 OK. Revokes all other sessions. |
| `POST /api/me/avatar` | `'fan', 'manager', 'admin'` | [`upload_avatar()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L223) | Avatar Upload | Multipart: `file` | 200 OK + `avatarPath`. Validated image format & size. |
| `DELETE /api/me/avatar` | `'fan', 'manager', 'admin'` | [`delete_avatar()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L243) | Avatar Upload | Header: `Bearer <token>` | 200 OK. Clears `avatarPath = NULL`. |

### 4.3 Site Branding & Global Settings

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/settings` | `public=True` | [`get_public_settings()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L254) | [`navbar.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/navbar.js) | None (Public) | 200 OK `{siteName, logoPath}`. |
| `PUT /api/admin/settings` | `'admin'` | [`update_branding_settings()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L265) | Admin Settings | JSON: `{siteName}` | 200 OK. Max 60 chars. Manager receives 403. |
| `POST /api/admin/settings/logo` | `'admin'` | [`upload_branding_logo()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L284) | Admin Settings | Multipart: `file` | 200 OK + `logoPath`. Validated branding logo. |

### 4.4 Manager Administration & Invitation Engine

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/admin/managers` | `'admin'` | [`list_managers()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L309) | Admin Panel | Header: `Bearer <token>` | 200 OK list of managers. |
| `POST /api/admin/managers/invite` | `'admin'` | [`invite_manager()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L320) | Admin Panel | JSON: `{teamName, email}` | 201 Created. Auto-revokes stale expired invites. 409 on active manager. |
| `GET /api/admin/invitations` | `'admin'` | [`list_invitations()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L371) | Admin Panel | Header: `Bearer <token>` | 200 OK list of pending invitations. |
| `DELETE /api/admin/invitations/<id>` | `'admin'` | [`revoke_invitation()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L384) | Admin Panel | URL Param: `id` | 200 OK. Sets `revokedAt = datetime('now')`. |
| `POST /api/admin/managers/<id>/revoke` | `'admin'` | [`revoke_manager()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L396) | Admin Panel | URL Param: `id` | 200 OK. Sets `status='revoked'` and kills all sessions. |
| `POST /api/admin/managers/<id>/reinstate` | `'admin'` | [`reinstate_manager()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L412) | Admin Panel | URL Param: `id` | 200 OK. Backfills squad requests. 409 if team slot taken. |
| `DELETE /api/admin/managers/<id>` | `'admin'` | [`delete_manager()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L435) | Admin Panel | URL Param: `id` | 200 OK. Nulls FK references, kills sessions, deletes user. |
| `GET /api/invitations/<token>` | `public=True` | [`validate_invitation()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L457) | Registration | URL Param: `token` | 200 OK `{valid, teamName, email}`. 410 if expired/used/revoked. |
| `POST /api/register/manager` | `public=True` | [`register_manager()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L498) | Registration | JSON: `{token, fullname, password}` | 201 Created + Token. Atomic check-and-consume. Backfills requests. |

### 4.5 Team Management & National Branding

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/teams` | `'fan', 'manager', 'admin'` | [`list_teams()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L552) | [`teams.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/teams.js) | Header: `Bearer <token>` | 200 OK list of teams. |
| `POST /api/teams` | `'admin'` | [`create_team()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L559) | [`teams.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/teams.js) | JSON: `{teamName, country, ...}` | Admin only. 403 for fans/managers. 409 on duplicate. |
| `GET /api/teams/<name>` | `'fan', 'manager', 'admin'` | [`get_team_detail()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L581) | [`roster.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/roster.js) | URL Param: `name` | 200 OK team record. |
| `PUT /api/teams/<name>` | `'admin'` | [`update_team()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L593) | [`teams.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/teams.js) | JSON: team update fields | Admin only. `teamName` is immutable. |
| `DELETE /api/teams/<name>` | `'admin'` | [`delete_team()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L618) | [`teams.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/teams.js) | URL Param: `name` | Admin only. 409 if team participates in series, has players, or managers. |
| `POST /api/teams/<name>/flag` | `'admin'` | [`upload_team_flag()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L642) | [`teams.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/teams.js) | Multipart: `file` | 200 OK + `flagPath`. Admin only. |

### 4.6 Player Management, Scoped CRUD & Assignments

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/players` | `'fan', 'manager', 'admin'` | [`list_players()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L697) | [`players.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/players.js) | Query: `?team=&role=&search=` | 200 OK list + server-computed `canEdit` boolean. |
| `POST /api/players` | `'admin', 'manager'` | [`create_player()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L735) | [`players.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/players.js) | JSON: player creation data | Manager team forced to assigned team. Admin can choose. |
| `GET /api/players/<pid>` | `'fan', 'manager', 'admin'` | [`get_player()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L790) | [`players.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/players.js) | URL Param: `pid` | 200 OK player detail + `canEdit`. |
| `PUT /api/players/<pid>` | `'admin', 'manager'` | [`update_player()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L807) | [`players.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/players.js) | JSON: player fields | SQL Scoped via `player_scope()`. Managers cannot alter team/country. |
| `DELETE /api/players/<pid>` | `'admin', 'manager'` | [`delete_player()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L836) | [`players.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/players.js) | URL Param: `pid` | SQL Scoped. 409 if locked in finalized squad of ongoing tournament. |
| `POST /api/players/<pid>/portrait` | `'admin', 'manager'` | [`upload_player_portrait()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L862) | [`players.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/players.js) | Multipart: `file` | 403 if Manager uploads for rival team player. |
| `PUT /api/players/<pid>/assignment` | `'admin'` | [`reassign_player()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L886) | [`roster.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/roster.js) | JSON: `{teamName}` | Admin only. 409 if player locked in active finalized squad. |

### 4.7 Series, Tournament Setup & Status Lifecycle

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/series` | `'fan', 'manager', 'admin'` | [`list_series()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L983) | [`series.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js) | Query: `?status=&format=&search=` | 200 OK series list. Each team includes `canSelectSquad` boolean. |
| `POST /api/series` | `'admin'` | [`create_series()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1042) | [`series.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js) | JSON: `{seriesName, format, teams[]}` | Admin only. Status forced to `upcoming`. Auto-dispatches notifications. |
| `GET /api/series/<id>` | `'fan', 'manager', 'admin'` | [`get_series_detail()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1110) | [`series.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js) | URL Param: `id` | 200 OK series detail. Draft squads hidden from fans and rivals. |
| `PUT /api/series/<id>` | `'admin'` | [`update_series()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1171) | [`series.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js) | JSON: update fields + teams list | Admin only. Team modifications allowed only when series is `upcoming`. |
| `DELETE /api/series/<id>` | `'admin'` | [`delete_series()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1254) | [`series.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js) | URL Param: `id` | Admin only. Cascades all series teams and squads. |
| `PUT /api/series/<id>/status` | `'admin'` | [`update_series_status()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1272) | [`series.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js) | JSON: `{status: 'running'/'finished'}` | Admin only. 409 if squads not final. 409 if reverting from finished. |

### 4.8 Squad Submission State Machine

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/series/<id>/squad/own` | `'manager'` | [`get_own_squad()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1315) | [`series.js` -> `openSquadSelectorModal()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js#L1119) | URL Param: `id` | 200 OK `{teamName, roster, selectedIDs, isLocked}` for manager's own team. |
| `PUT /api/series/<id>/squad/own` | `'manager'` | [`save_own_squad_draft()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1349) | [`series.js` -> `handleSaveSquad(false)`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js#L1297) | JSON: `{playerIDs[]}` | Saves draft. 409 if series not upcoming or squad already locked. |
| `POST /api/series/<id>/squad/own/submit` | `'manager'` | [`submit_own_squad_final()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1357) | [`series.js` -> `handleSaveSquad(true)`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js#L1297) | JSON: `{playerIDs[]}` | 400 if < 11 players. Locks squad permanently as `final`. |
| `GET /api/series/<id>/teams/<name>/squad` | `'fan', 'manager', 'admin'` | [`view_series_squad_readonly()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1365) | [`series.js` -> `openSquadViewModal()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/series.js#L1332) | URL Params: `id`, `name` | Read-only squad viewer. Draft squads are hidden from rivals and fans. |
| `GET /api/manager/squad-requests` | `'manager'` | [`manager_squad_requests()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1407) | Manager Inbox | Header: `Bearer <token>` | 200 OK open series awaiting manager's team squad submission. |

### 4.9 Notifications Inbox Engine

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `GET /api/notifications` | `'manager'` | [`get_manager_notifications()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1424) | [`inbox.html`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/inbox.html) | Header: `Bearer <token>` | 200 OK notifications scoped to `recipientID = g.user['id']`. |
| `GET /api/notifications/unread-count` | `'manager'` | [`get_unread_count()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1436) | [`navbar.js`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/navbar.js) | Header: `Bearer <token>` | 200 OK `{unreadCount: N}`. Controls inbox badge. |
| `PUT /api/notifications/<id>/read` | `'manager'` | [`mark_notification_read()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1444) | [`inbox.html`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/inbox.html) | URL Param: `id` | 200 OK. Marks `isRead=1` and sets `readAt`. |
| `PUT /api/notifications/read-all` | `'manager'` | [`mark_all_notifications_read()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1453) | [`inbox.html`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/inbox.html) | Header: `Bearer <token>` | 200 OK. Marks all notifications read for caller. |

### 4.10 Real-Time Outbox & Event Streaming (SSE)

| Route & Method | Policy | Backend Handler | Frontend Invocation | Request / Payload | Response & Constraints |
|---|---|---|---|---|---|
| `POST /api/events/ticket` | `'fan', 'manager', 'admin'` | [`issue_events_ticket()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1476) | Event Listener | Header: `Bearer <token>` | 200 OK single-use 30s ticket for EventSource. |
| `GET /api/events` | `public=True` | [`events_stream()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1487) | EventSource | Query: `?ticket=<ticket>` | `text/event-stream`. Checks active user status on each loop. |
| `GET /api/changes` | `'fan', 'manager', 'admin'` | [`poll_changes()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1545) | Polling Fallback | Query: `?since=<seq>` | 200 OK scoped changes via `visible_changes()`. |
| `GET /api/stats/overview` | `'fan', 'manager', 'admin'` | [`stats_overview()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1566) | Dashboard Stats | Header: `Bearer <token>` | 200 OK summary stats. Unauthenticated calls return 401 (D1). |
| `GET /api/squads` | `'fan', 'manager', 'admin'` | [`list_squads()`](file:///c:/Users/E-TIME/Cricket%20Team%20&%20Player%20Registry/app.py#L1582) | Roster Overview | Header: `Bearer <token>` | 200 OK overview. Unauthenticated calls return 401 (D1). |
