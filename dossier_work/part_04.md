# PART 4: Accounts, Roles and Permissions

## 4.1 Account Archetypes & Role Lifecycles

The application implements four distinct user security contexts (`Guest`, `fan`, `manager`, `admin`). The database strictly constrains user roles via a SQL `CHECK (role IN ('fan','manager','admin'))` constraint on the `users` table [VERIFIED: `migrations.py:44`].

### 1. Anonymous Visitor (`ACC-001: Guest`)
- **Purpose:** Unauthenticated web user exploring public promotional materials and seeking access.
- **Creation:** N/A (no database record exists).
- **Authentication:** Unauthenticated. No bearer token.
- **Lifecycle:** Ephemeral session in browser memory.
- **Accessible Pages:** `landing.html`, `login.html`, `signup.html`, `register-manager.html`.
- **Blocked Pages:** All other 7 pages (`index.html`, `teams.html`, `roster.html`, `players.html`, `series.html`, `admin.html`, `profile.html`). Guarded by `shell.js` and inline guards which redirect to `landing.html`.
- **Allowed API Endpoints:** Exactly 7 public routes (`POST /api/login`, `POST /api/register`, `GET /api/invitations/<token>`, `POST /api/register/manager`, `GET /api/settings`, `POST /api/contact`, `GET /api/events`). All other 45 endpoints return HTTP 401.

### 2. Registered Cricket Fan (`ACC-002: fan`)
- **Purpose:** Authenticated enthusiast with read-only access to browse teams, rosters, player profiles, tournaments, and finalized squads.
- **Creation:** Public self-service registration at `signup.html` via `POST /api/register`.
- **Privilege Escalation Guard:** The server strictly forces `role = 'fan'` and `teamName = NULL` on all public registrations, ignoring any client-submitted `role`, `isAdmin`, or `adminKey` fields [VERIFIED: `app.py:125`, `test_fan_registration_privilege_escalation`].
- **Authentication:** Credentials exchanged at `POST /api/login` for a 7-day bearer token.
- **Lifecycle:** Permanent account (`status = 'active'`). Cannot be deleted or revoked via the admin console (admin console only manages team managers).
- **Editable Profile Data:** Can update `fullname`, `email` (subject to uniqueness), `avatarPath` (upload/delete), and `password` via `profile.html`. Cannot modify `role`, `teamName`, or `status` (`PUT /api/me` rejects these with HTTP 400).
- **Restrictions:** Strictly read-only on all domain entities (teams, players, series, squads). Attempting any mutation returns HTTP 403 [VERIFIED: `test_fan_forbidden_mutations`].

### 3. Team Manager (`ACC-003: manager`)
- **Purpose:** Official representative of exactly one national cricket team. Responsible for maintaining team player portraits, editing player attributes, and managing tournament squad submissions for that team.
- **Creation:** **Invitation-Only**. Cannot self-register. Must be invited by an Administrator via `POST /api/admin/managers/invite`. Redeems invitation token at `register-manager.html` via `POST /api/register/manager` [VERIFIED: `app.py:375`].
- **Team Binding:** Cryptographically and relationally bound to exactly one team (`users.teamName`). Database enforces:
  `CHECK ((role = 'manager' AND teamName IS NOT NULL) OR (role <> 'manager' AND teamName IS NULL))` [VERIFIED: `migrations.py:51`].
- **Cardinality Constraint:** Exactly **one active manager per team**. Enforced by partial unique index `uq_one_active_manager_per_team ON users(teamName) WHERE role = 'manager' AND status = 'active'` [VERIFIED: `migrations.py:92`].
- **Lifecycle:**
  - `active`: Normal operational status.
  - `revoked`: Administratively suspended by admin via `POST /api/admin/managers/<id>/revoke`. Instantly kills all active manager sessions by deleting all matching rows from `sessions` table [VERIFIED: `app.py:440`]. Revoked managers cannot log in (`HTTP 401: Account has been revoked. Contact administrator.`).
  - `reinstated`: Restored to active status by admin via `POST /api/admin/managers/<id>/reinstate`.
  - `deleted`: Permanently removed by admin via `DELETE /api/admin/managers/<id>`. To prevent foreign key constraint violations, `SquadSubmission.submittedBy` is explicitly set to `NULL` prior to deletion [VERIFIED: `app.py:495`, `test_delete_manager_with_submitted_squads_succeeds`].
- **Operational Scope:** Strictly isolated to own team:
  - Can edit players belonging to own team (`PUT /api/players/<pid>`).
  - Can upload portraits for own team players (`POST /api/players/<pid>/portrait`).
  - Can save draft squads for own team in enrolled series (`PUT /api/series/<id>/squad/own`).
  - Can finalize and lock squads for own team (`POST /api/series/<id>/squad/own/submit`).
  - **Cannot** edit players of rival teams (returns HTTP 403).
  - **Cannot** reassign players to another team (returns HTTP 200 but ignores `teamName`).
  - **Cannot** view draft squads of rival teams (draft events hidden in `change_log` and series views).
  - **Cannot** create, edit, or delete teams or series.

### 4. System Administrator (`ACC-004: admin`)
- **Purpose:** Platform superuser responsible for organizational governance, series creation, team management, manager delegations, and site branding.
- **Creation:** Initial seed data account (`admin@cricket.com`). No registration endpoint exists to create new admins.
- **Authentication:** Credentials exchanged at `POST /api/login`.
- **Lifecycle:** Permanent root administrator account.
- **Operational Scope:**
  - Full CRUD on Teams (`POST/PUT/DELETE /api/teams`).
  - Full CRUD on Players (`POST/PUT/DELETE /api/players`).
  - Full CRUD on Series (`POST/PUT/DELETE /api/series`).
  - Issues, revokes, and tracks manager invitations (`/api/admin/invitations`).
  - Revokes, reinstates, and deletes managers (`/api/admin/managers`).
  - Modifies global branding and site settings (`/api/admin/settings`).
  - **Excluded from Squad Selection:** Admins **cannot draft or submit squads** on behalf of teams. `GET/PUT /api/series/<id>/squad/own` returns HTTP 403 for Admins [VERIFIED: `test_squad_section8_ui_flags_and_access`]. In series views, `canSelectSquad` is strictly `false` for Admins.

---

## 4.2 Comprehensive RBAC Permission Matrix

| System Action / Operation | Guest | Fan | Manager (Own Team) | Manager (Rival Team) | Admin | Enforced Where | Verified Evidence |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **View Landing Page** | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | Public HTTP | `landing.html` |
| **View Authenticated Dashboard** | DENY (Redirect) | ALLOW | ALLOW | ALLOW | ALLOW | Client Guard | `shell.js:43` |
| **User Login** | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `app.py:145` |
| **Fan Self-Registration** | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `app.py:110` |
| **Redeem Manager Invitation** | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `app.py:375` |
| **Browse Teams Catalogue** | DENY (401) | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `@access('fan','manager','admin')` |
| **Create New Team** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Edit Team Details** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Upload Team Flag** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Delete Team** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW (Pre-flight) | Backend API | `app.py:605` (4 blockers) |
| **Browse Global Players** | DENY (401) | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `@access('fan','manager','admin')` |
| **Add Player (Global)** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `app.py:815` |
| **Add Player (Own Team)** | DENY (401) | DENY (403) | ALLOW | DENY (403) | ALLOW | Backend API | `app.py:810` |
| **Edit Player Details (Own Team)**| DENY (401) | DENY (403) | ALLOW | DENY (403) | ALLOW | Backend + SQL | `rbac.py:player_scope` |
| **Edit Player Details (Rival Team)**| DENY (401)| DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend + SQL | `app.py:840` |
| **Reassign Player Team** | DENY (401) | DENY (403) | DENY (Ignored)| DENY (403) | ALLOW | Backend API | `app.py:835` |
| **Upload Player Portrait** | DENY (401) | DENY (403) | ALLOW (Own) | DENY (403) | ALLOW | Backend API | `app.py:855` |
| **Delete Player** | DENY (401) | DENY (403) | ALLOW (Own) | DENY (403) | ALLOW | Backend API | `app.py:870` |
| **Create Tournament / Series** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Edit Series Details** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Delete Series** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Select / Draft Squad** | DENY (401) | DENY (403) | ALLOW (Own) | DENY (403) | DENY (403) | Backend API | `@access('manager')` |
| **Finalize & Lock Squad** | DENY (401) | DENY (403) | ALLOW (Own) | DENY (403) | DENY (403) | Backend + DB | `trg_squad_not_locked` |
| **View Finalized Squad** | DENY (401) | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `app.py:1200` |
| **View Rival Draft Squad** | DENY (401) | DENY (Hidden)| ALLOW (Own) | DENY (Hidden)| ALLOW | Backend API | `rbac.py:can_view_squad` |
| **Issue Manager Invitation** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Revoke Manager Invitation** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Revoke / Reinstate Manager**| DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Delete Manager Account** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Update Site Branding** | DENY (401) | DENY (403) | DENY (403) | DENY (403) | ALLOW | Backend API | `@access('admin')` |
| **Update Personal Profile** | DENY (401) | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `app.py:195` |
| **Submit Public Contact Form**| ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | Backend API | `app.py:1500` |

---

## 4.3 Data Isolation & Tenant Scoping Mechanisms

Cross-tenant data leakage between rival national cricket teams is prevented using a defense-in-depth model across three software layers:

### 1. SQL Query Scoping (`rbac.player_scope`)
When a mutation occurs on the `Players` table, the backend dynamically binds the executing user's team identity into the SQL `WHERE` clause:
```python
def player_scope(user):
    if user['role'] == 'admin':
        return '1=1', []
    return 'LOWER(teamName) = LOWER(?)', [user.get('teamName') or '']
```
If a manager attempts to pass the `playerID` of an Australian player while authenticated as the Pakistan manager, the update statement evaluates `WHERE playerID = 'aus_01' AND LOWER(teamName) = 'pakistan cricket team'`. SQLite finds 0 rows, and the backend raises `ApiError('Forbidden: you can only manage players of your own team', 403)`.

### 2. Team Reassignment Prevention
A manager editing their own player might attempt to smuggle `'teamName': 'Indian Cricket Team'` in the JSON body. The backend explicitly purges tenant identifiers:
```python
if g.user['role'] == 'manager':
    for forbidden in ('teamName', 'country', 'playerNationality'):
        fields.pop(forbidden, None)
```
The manager can update player name, batting style, or bowling position, but the player's team affiliation remains permanently locked [VERIFIED: `test_manager_cannot_reassign_own_player_team`].

### 3. Draft Squad Isolation (`rbac.can_view_squad`)
Draft squads are tactical tournament secrets. A manager must not observe a rival team's provisional squad selections before formal lock:
```python
def can_view_squad(user, status, team_name):
    if user['role'] == 'admin':
        return True
    if status == 'final':
        return True
    if user['role'] == 'manager' and (user.get('teamName') or '').lower() == (team_name or '').lower():
        return True
    return False
```
If `status != 'final'` and the requester is a rival manager or a fan, `GET /api/series/<id>/teams/<team>/squad` strips the player roster and returns `{'status': 'draft', 'squad': []}` [VERIFIED: `test_change_log_propagation_and_draft_scoping`].

---

## 4.4 Privilege Escalation Defenses & Immutability

1. **Role Escalation via Registration:**
   The public registration endpoint `POST /api/register` extracts only `fullname`, `email`, and `password`. It hardcodes `role = 'fan'`, `teamName = NULL`, and `status = 'active'` directly into the SQL insert statement. Any client payloads attempting `{"role": "admin", "isAdmin": 1}` are safely ignored [VERIFIED: `test_fan_registration_privilege_escalation`].
2. **Role Escalation via Profile Update:**
   The profile endpoint `PUT /api/me` inspects the incoming JSON payload keys before processing. If any reserved administrative fields are present:
   ```python
   if {'role', 'teamName', 'status'} & data.keys():
       raise ApiError('role, teamName and status cannot be changed', 400)
   ```
   Users cannot promote themselves, reassign their managed team, or self-reinstate a revoked status [VERIFIED: `test_profile_update_cannot_escalate_role`].
3. **Immutability of Finalized Squads:**
   Once a squad is finalized (`SquadSubmission.status = 'final'`), the database trigger `trg_squad_not_locked` actively blocks any further rows from being inserted into `SeriesSquadPlayers`. Even if an administrative attacker bypassed application checks, SQLite raises an engine-level abort: `RAISE(ABORT, 'squad is final and locked')`.
4. **No Role-Change Route Exists:**
   The entire application contains **zero routes to alter an existing user's role**. A fan cannot be promoted to manager or admin; a manager cannot be converted to admin. To become a manager, an email must receive an invitation and complete tokenized onboarding as a distinct new user entity.
