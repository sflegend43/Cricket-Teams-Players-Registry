# Diagram Specification Blueprint: Cricket Team & Player Registry (`CricketStats Pro`)

> **How to use this file:** Give this entire `diagramdetail.md` file to Claude (or any LLM) and ask it to generate **Draw.io-compatible Mermaid code** for any or all of the 10 UML diagrams (+ ERD) listed below. Every route, table, column, constraint, actor, state transition, validation rule, and component in this file is extracted directly from the live codebase (`app.py`, `rbac.py`, `migrations.py`, `media.py`, `cricket_stats.db`, HTML/JS frontend, and `tests/test_rbac_constraints.py`).

---

## 0. Mandatory Rules for Diagram Generation (Avoid All Common UML Mistakes)

When generating Mermaid / Draw.io diagrams from this specification, strictly obey these software-house & UML 2.5 rules:

1. **System Name Consistency:** Always refer to the system as **`Cricket Team & Player Registry (CricketStats Pro)`**.
2. **No Legacy / Non-Existent Features:** Do **NOT** include `Matches`, `BallByBall`, `PlayingXI`, `MatchState`, `Venue`, `Umpire`, `notifications` (dropped in migration v14), `Squad` (dormant legacy table), `rankings.html`, `records.html`, `stats.html`, `transitions.js`, `auth.js`, `enhance.js`, `Main.dc.html`, `captain/vice-captain UI`, `series dates/status/format`, or `deadlines`—none of those exist in the active application.
3. **Use Case Diagram Rules:**
   - Use **Verb + Noun** names (`Log In`, `Submit Series Squad`, `Invite Manager`), never bare nouns (`Bank`, `COD`).
   - Only use **Association** (actor to use case), **Generalization** (`Guest <|-- Fan`), **`<<include>>`** (mandatory sub-flow: base `-.->|<<include>>| included`), and **`<<extend>>`** (optional/conditional flow: extension `-.->|<<extend>>| base`).
   - **NEVER** use `<<depend>>` in a Use Case Diagram, and **NEVER** wire every use case to `Log In` via `<<include>>`.
4. **Class Diagram Rules:**
   - PascalCase singular class names (`User`, `Admin`, `Manager`, `Fan`, `Team`, `Player`, `Series`, `SquadSubmission`, `SeriesSquadPlayer`, `Invitation`, `Session`, `AppSetting`, `ContactMessage`, `AuditLog`, `ChangeLog`).
   - Private attributes (`-`), public methods (`+`), protected (`#`) where inherited.
   - UML parameter syntax: `methodName(paramName: Type): ReturnType` (NOT `Type paramName`). No spaces in method names.
   - Standard multiplicities: `0..1`, `1`, `0..*`, `1..*` (NEVER `n`).
   - Represent object relationships with Associations / Aggregations / Compositions—do **NOT** duplicate raw FK attributes (like `teamName` or `userID`) inside domain classes when an association line already connects those classes.
5. **Object Diagram Rules:**
   - Header format: `objectName : ClassName` (underlined in UML; matching exact Class Diagram casing).
   - Slot format: `attributeName = value` (NO `+` visibility prefix, NO `:` separator).
   - Attribute names must match the Class Diagram; links may only connect objects whose classes share an association in the Class Diagram.
6. **Component & Deployment Diagram Rules:**
   - Components are software modules (`<<component>>`), NOT domain nouns/actors (`Player`, `Team`, `Admin`). Use Provided (`—O`) and Required (`—(`) interfaces with meaningful names (`IRBACGuard`, `IMediaPipeline`, `ISquadWorkflow`).
   - Deployment connects **Node-to-Node** (`<<device>>` / `<<executionEnvironment>>`), NEVER artifact-to-artifact across node boundaries. Label connections with protocols (`<<HTTP / JSON / SSE>>`, `<<SQLite3 / WAL>>`, `<<HTTPS>>`).
7. **Sequence Diagram Rules:**
   - **NEVER** put a black start dot (`● 1 : start`) sending a message to a human actor. The actor initiates the first message directly.
   - Put `[guard]` conditions in brackets on **every** `alt`, `else`, `opt`, and `loop` block.
   - Keep one cohesive use case per diagram (do NOT tack `opt logout` onto unrelated flows).
   - Activation bars (`activate`/`deactivate`) must stay continuous across active calls and terminate cleanly on return.
   - Include real HTTP endpoints, status codes (`200`, `201`, `400`, `401`, `403`, `404`, `409`, `410`, `429`), and dashed return messages.
8. **Communication (Collaboration) Diagram Rules:**
   - Only show interacting `:Actor` and `:Component/:Object` boxes—**NEVER** create fake `initialize` or `end`/`End`/`END` boxes.
   - Use hierarchical Dewey decimal numbering (`1`, `1.1`, `1.2`, `2`, `2.1`) and show return/response flows.
9. **Activity Diagram Rules:**
   - Organize into **Swimlanes (Partitions)**: e.g., `Actor (User)` | `Browser UI` | `Flask API & RBAC` | `SQLite Database`.
   - Keep Decision Diamonds empty (`{ }`) and put `[guard]` conditions on outgoing arrows.
   - Every failure/retry loop must allow exiting/cancelling (no infinite loop traps).
10. **State Machine Diagram Rules:**
    - Model **single-entity / object lifecycles** (e.g., `SquadSubmission`, `Invitation`, `ManagerAccount`, `Session`, `PlayerAssignment`)—**NEVER** model UI button-click flowcharts (`click login`, `click delete`).
    - States must be **nouns/adjectives** (`Pending`, `Draft`, `Final`, `Open`, `Used`, `Revoked`, `Expired`, `Active`).
    - Transitions must follow **`event [guard] / action`**.
11. **Package Diagram Rules:**
    - Packages represent **architectural layers / subsystems** (NOT individual classes/actors).
    - Arrows point **from consumer/dependent package to provider/imported package** (`Consumer -.->|<<import>>| Provider`). Never use `<<depends>>` (use plain dashed dependency or `<<import>>` / `<<access>>` / `<<merge>>`).

---

## 1. Project Architecture & Active Codebase Inventory

### 1.1 Tech Stack & Runtime
- **Application Name:** Cricket Team & Player Registry (`CricketStats Pro`)
- **Backend Runtime:** Python `3.14.2`, Flask `3.1.2` (`app.py`, `1,598` lines), Werkzeug `3.1.4`, Pillow `13.0.0`, SQLite `3.50.4` (WAL journal mode, `PRAGMA foreign_keys = ON`, `PRAGMA busy_timeout = 5000`)
- **Server Binding:** `127.0.0.1:5001` (`debug=True` in `app.py`; Windows auto-restart launcher `Start_App.bat`)
- **Frontend Architecture:** Static HTML5 + CSS3 + Vanilla ES6+ JavaScript (no Jinja2 templates, no React/Vue/jQuery). Flask serves static `.html` via `send_from_directory` and enforces an extension allowlist (`PUBLIC_ASSET_EXTENSIONS`) in `serve_file()`.
- **External Network Dependencies:** Google Fonts (`Inter`, `Archivo`, `Cabinet Grotesk`), FlagCDN (`https://flagcdn.com/...`) as client-side fallback for country flags.
- **Test Suite:** `pytest` (`tests/test_rbac_constraints.py`, 17 tests verifying RBAC, isolation, invitations, squad rules, change_log scoping).

### 1.2 Active Backend Modules (4 Python Modules)
| File | Role / Responsibility |
|---|---|
| `app.py` | Flask application (`static_folder=None`), 18 page/static routes + 52 `/api/` endpoints, series/squad workflow engine, SSE stream & change polling, asset serving allowlist |
| `rbac.py` | Deny-by-default `/api/` gate (`setup_rbac`), `@access(*roles, public=...)` decorator, `assert_rbac_policies()`, Bearer SHA-256 session lifecycle, sliding 7-day expiry, in-memory rate throttling (`LOGIN_ATTEMPTS`), `write_txn()` (`BEGIN IMMEDIATE`), `ApiError`, input validators (`str_field`, `email_field`, `password_field`), `record_audit()`, `record_change()` |
| `migrations.py` | Incremental SQLite schema migration engine (`v1`–`v15`), creates tables, CHECK constraints, partial unique indexes, and DB triggers |
| `media.py` | Pillow image pipeline (`process_and_save_image`): validates `.png/.jpg/.jpeg/.webp` (blocks SVG), enforces `3 MB` max upload, verifies image integrity, strips EXIF via re-encode, resizes within `max_dim` (`512x512` avatar/team/branding, `600x800` player/player_pic, `400x300` flag), saves with UUID filename (or sanitized player name for `player_pic`) |

### 1.3 Active Frontend Pages & Scripts (11 HTML Pages, 8 Active JS Files)
- **Public Pages (`data-variant="public"`):**
  1. `landing.html` (`/`, `/landing`, `/landing.html`) — Public overview + `#contactModal` (`POST /api/contact`). Loads `navbar.js`.
  2. `login.html` — Login form (`POST /api/login`), remember-me email (`cricketRememberEmail`), password visibility toggle, "Forgot password" notice. Loads `navbar.js`, `login.js`.
  3. `signup.html` — Fan registration (`POST /api/register`, client validates min 8 chars + confirm password). Loads `navbar.js`, `signup.js`.
  4. `register-manager.html` (`/register-manager?token=...`) — Manager onboarding (`GET /api/invitations/<token>`, `POST /api/register/manager`). Loads `navbar.js` + inline script.
- **Authenticated Pages (guarded by `cricketUser` check + `shell.js` + `navbar.js` `data-variant="app"`):**
  5. `index.html` (`/dashboard`, `/index.html`) — Dashboard KPIs (`GET /api/stats/overview`), SVG bar chart, `#squadsModal` (`GET /api/squads`), `#seriesModal` (`GET /api/series`). Loads `navbar.js`, `shell.js`, `logic.js`.
  6. `players.html` — Player Registry grid, search/team/role filters, `#playerCardModal`, `#addModal`, `#editModal`, `#deleteModal`, portrait upload (`POST /api/players/<pid>/portrait`). Loads `navbar.js`, `shell.js`, `players.js`.
  7. `teams.html` — Teams Directory cards, search, `#addTeamModal`, `#editTeamModal`, `#deleteTeamModal`, `#api/upload` local logo picker. Loads `navbar.js`, `shell.js`, `teams.js`.
  8. `roster.html` (`/roster?team=...` and `/teams/<team_name>/roster`) — Single unified roster table with role filter pills, search, featured player panel, `#playerDetailModal`, `#addPlayerModal` (Admin), CSV export. Loads `navbar.js`, `shell.js`, `roster.js`.
  9. `series.html` (`/series`, `/series.html`) — Series cards, favorite/own-team pinning (`PUT /api/me` `preferredTeam` for Fans), `#seriesFormModal` (Admin create/edit), `#deleteSeriesModal` (Admin), `#squadSelectModal` (Manager draft/submit), `#squadViewModal` (read-only view + role mix meter + CSV copy). Loads `shell.js`, `navbar.js`, `series.js`.
  10. `admin.html` (`/admin`, `/admin.html`) — Admin Console (Admin only): Manager coverage KPIs, Invite Manager form (`POST /api/admin/managers/invite`), Managers table (Revoke/Reinstate/Delete), Invitations table (Copy/Revoke), Platform Branding tab (`PUT /api/admin/settings`, `POST /api/admin/settings/logo`). Loads `navbar.js` + inline script.
  11. `profile.html` (`/profile`, `/profile.html`) — Account profile (`GET/PUT /api/me`), avatar upload/remove (`POST/DELETE /api/me/avatar`), password change (`PUT /api/me/password` revoking other sessions). Loads `navbar.js` + inline script.
- **Note on Unused/Legacy Files (Exclude from active runtime diagrams):** `auth.js`, `transitions.js` (`DataSync`), `enhance.js`, `Main.dc.html`, `seed_data.py`, `seed_players.py`, `fix_roles.py`, `reset_db.py`, `backup_db.py`, `dump_schema.py`, `print_schema.py`.

---

## 2. Actors & Role-Based Access Control (RBAC) Matrix

### 2.1 Four System Actors
1. **`Guest` (Unauthenticated Visitor):** Can view `landing.html`, `login.html`, `signup.html`, `register-manager.html`, fetch `GET /api/settings`, validate invite token `GET /api/invitations/<token>`, register as Fan (`POST /api/register`), register as Manager with invite token (`POST /api/register/manager`), log in (`POST /api/login`), and submit contact form (`POST /api/contact`). Blocked (`401`) from all protected `/api/` routes.
2. **`Fan` (Authenticated Read-Only User, `role = 'fan'`, `teamName = NULL`):** Inherits `Guest` public capabilities plus: view dashboard, teams, players, rosters, series, finalized squads; update own profile (`fullname`, `email`, `preferredTeam`), change own password, upload/delete own avatar, log out, subscribe to SSE/changes. Strictly `403 Forbidden` on all Team, Player, Series, Squad, and Admin mutations.
3. **`Manager` (Authenticated Team Manager, `role = 'manager'`, `teamName != NULL`):** Inherits `Fan` read/profile capabilities plus:
   - Create, edit, delete, and upload portraits for **own team's players only** (cannot modify `teamName`, `nationality`, or `country`; cannot delete players locked in a `final` squad).
   - View own team's `draft`/`pending`/`final` squads (`GET /api/series/<id>/squad/own`, `GET /api/manager/squad-requests`).
   - Save draft (`PUT /api/series/<id>/squad/own`) and finalize/lock squad (`POST /api/series/<id>/squad/own/submit`) for own enrolled team.
   - Cannot manage teams, series, other teams' players/drafts, or admin routes (`403`).
4. **`Admin` (System Administrator, `role = 'admin'`, `teamName = NULL`):** Full system control:
   - All read access including viewing any team's `draft`/`pending`/`final` squad.
   - Team CRUD + flag/logo upload (`POST/PUT/DELETE /api/teams`, `POST /api/teams/<name>/flag`, `POST /api/upload`).
   - Global Player CRUD + portrait upload + reassign team (`PUT /api/players/<pid>/assignment`).
   - Series CRUD (`POST/PUT/DELETE /api/series`).
   - Manager Lifecycle & Invitations (`POST /api/admin/managers/invite`, `DELETE /api/admin/invitations/<id>`, `POST .../revoke`, `POST .../reinstate`, `DELETE /api/admin/managers/<id>`).
   - Platform Branding (`PUT /api/admin/settings`, `POST /api/admin/settings/logo`).
   - Dev/Seed gates (`POST /api/seed`, `POST /api/dev/reset` when `APP_ENV=dev`).
   - *Note:* Admin cannot create/edit/delete `Fan` accounts or view `audit_log` / `contact_messages` via UI (no endpoints exist for those).

---

## 3. Complete Database Schema (SQLite v15 — 15 Application Tables)

> Use this section for **ERD**, **Class Diagram**, and **Object Diagram** alignment.

1. **`users`**
   - `id` INTEGER PK AUTOINCREMENT
   - `fullname` TEXT NOT NULL
   - `email` TEXT NOT NULL UNIQUE COLLATE NOCASE
   - `password` TEXT NOT NULL (`pbkdf2:sha256` on new users; `scrypt` on older seeds; min 8, max 128 chars)
   - `role` TEXT NOT NULL DEFAULT `'fan'` `CHECK (role IN ('fan','manager','admin'))`
   - `teamName` TEXT FK -> `Team(teamName)`
   - `status` TEXT NOT NULL DEFAULT `'active'` `CHECK (status IN ('active','revoked'))`
   - `avatarPath` TEXT
   - `created` TEXT DEFAULT `datetime('now')`
   - `lastLogin` TEXT
   - `createdBy` INTEGER FK -> `users(id)`
   - `preferredTeam` TEXT (added in migration v15)
   - **Table Constraint:** `CHECK ((role = 'manager' AND teamName IS NOT NULL) OR (role <> 'manager' AND teamName IS NULL))`
   - **Partial Unique Index:** `uq_one_active_manager_per_team` ON `users(teamName) WHERE role = 'manager' AND status = 'active'`

2. **`sessions`**
   - `tokenHash` TEXT PK (SHA-256 of 32-byte `token_urlsafe`)
   - `userID` INTEGER NOT NULL FK -> `users(id) ON DELETE CASCADE`
   - `created` TEXT DEFAULT `datetime('now')`
   - `lastSeen` TEXT DEFAULT `datetime('now')`
   - `expiresAt` TEXT NOT NULL (`+7 days`, sliding renewal when `lastSeen < datetime('now', '-1 hour')`)
   - `userAgent` TEXT
   - **Index:** `ix_sessions_user` ON `sessions(userID)`

3. **`invitations`**
   - `id` INTEGER PK AUTOINCREMENT
   - `tokenHash` TEXT NOT NULL UNIQUE (SHA-256 of 32-byte `token_urlsafe`)
   - `teamName` TEXT NOT NULL FK -> `Team(teamName)`
   - `email` TEXT NOT NULL COLLATE NOCASE
   - `createdBy` INTEGER NOT NULL FK -> `users(id)`
   - `createdAt` TEXT DEFAULT `datetime('now')`
   - `expiresAt` TEXT NOT NULL (`+3 days`)
   - `usedAt` TEXT
   - `usedBy` INTEGER FK -> `users(id)`
   - `revokedAt` TEXT
   - **Partial Unique Index:** `uq_one_open_invite_per_team` ON `invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL`

4. **`Team`** (10 real national teams + 1 test artifact)
   - `teamName` TEXT PK
   - `country` TEXT NOT NULL
   - `headCoach` TEXT
   - `managerName` TEXT
   - `teamType` TEXT DEFAULT `'National'`
   - `teamLogo` TEXT
   - `countryLogo` TEXT
   - `flagPath` TEXT

5. **`Players`** (250 rows)
   - `playerID` TEXT PK (e.g. `P0004342B` or `secrets.token_hex(4)`)
   - `playerName` TEXT NOT NULL
   - `playerDOB` TEXT NOT NULL
   - `playerNationality` TEXT NOT NULL
   - `playerRole` TEXT (`Batsman`, `Bowler`, `AllRounder`, `WicketKeeper`)
   - `teamName` TEXT FK -> `Team(teamName) ON DELETE SET NULL`
   - `playerPic` TEXT
   - `battingStyle` TEXT
   - `bowlingStyle` TEXT
   - `battingOrder` TEXT DEFAULT `'Middle Order'` (`Top Order`, `Middle Order`, `Lower Order`, `Tail`)
   - `battingPosition` TEXT (`TOP_ORDER`, `MIDDLE_ORDER`, `LOWER_ORDER`, `TAIL`)
   - `portraitPath` TEXT

6. **`Series`**
   - `seriesID` INTEGER PK AUTOINCREMENT
   - `seriesName` TEXT NOT NULL
   - `seriesType` TEXT NOT NULL (`Bilateral`, `Tri-Series`, `Quad-Series`, `Tournament`, `Knockout`, `League`, `ICC Event`)
   - `teamsCount` INTEGER NOT NULL DEFAULT 2

7. **`SeriesTeams`**
   - `id` INTEGER PK AUTOINCREMENT
   - `seriesID` INTEGER NOT NULL FK -> `Series(seriesID) ON DELETE CASCADE`
   - `teamName` TEXT NOT NULL FK -> `Team(teamName) ON DELETE CASCADE`
   - `UNIQUE(seriesID, teamName)`

8. **`SquadSubmission`**
   - `seriesID` INTEGER NOT NULL FK -> `Series(seriesID) ON DELETE CASCADE`
   - `teamName` TEXT NOT NULL FK -> `Team(teamName) ON DELETE CASCADE`
   - `status` TEXT NOT NULL DEFAULT `'pending'` `CHECK (status IN ('pending','draft','final'))`
   - `submittedBy` INTEGER FK -> `users(id)`
   - `updated` TEXT DEFAULT `datetime('now')`
   - `finalizedAt` TEXT
   - `PRIMARY KEY (seriesID, teamName)`

9. **`SeriesSquadPlayers`**
   - `id` INTEGER PK AUTOINCREMENT
   - `seriesID` INTEGER NOT NULL FK -> `Series(seriesID) ON DELETE CASCADE`
   - `teamName` TEXT NOT NULL FK -> `Team(teamName) ON DELETE CASCADE`
   - `playerID` TEXT NOT NULL FK -> `Players(playerID) ON DELETE CASCADE`
   - `isCaptain` INTEGER DEFAULT 0 *(DB column only; unused by UI)*
   - `isViceCaptain` INTEGER DEFAULT 0 *(DB column only; unused by UI)*
   - `UNIQUE(seriesID, teamName, playerID)`
   - **Trigger 1 (`trg_squad_player_in_team`):** `BEFORE INSERT` aborts if player's `Players.teamName != NEW.teamName` (`'player does not belong to this team'`).
   - **Trigger 2 (`trg_squad_not_locked`):** `BEFORE INSERT` aborts if `SquadSubmission.status = 'final'` (`'squad is final and locked'`).

10. **`Squad`** *(dormant legacy table read only by `GET /api/squads`)*: `squadID` PK, `teamName` UNIQUE FK -> `Team(teamName) ON DELETE CASCADE`, `squadName`, `format`, `playerCount`.
11. **`app_settings`**: `key` PK (`'siteName'`, `'logoPath'`), `value`, `updatedBy` FK -> `users(id)`, `updated`.
12. **`audit_log`**: `id` PK, `userID` (no FK), `action` (`USER_REGISTER`, `LOGIN_SUCCESS`, `PROFILE_UPDATE`, `PASSWORD_CHANGE`, `SETTINGS_UPDATE`, `MANAGER_INVITE`, `INVITE_REVOKE`, `MANAGER_REVOKE`, `MANAGER_REINSTATE`, `MANAGER_DELETE`, `TEAM_CREATE`, `TEAM_UPDATE`, `TEAM_DELETE`, `TEAM_FLAG_UPDATE`, `PLAYER_CREATE`, `PLAYER_PORTRAIT`, `PLAYER_REASSIGN`, `SERIES_CREATE`, `SERIES_UPDATE`, `SERIES_DELETE`), `target`, `detail`, `ip`, `created`. Index: `ix_audit_log_created`.
13. **`change_log`**: `seq` PK AUTOINCREMENT, `entity` (`users`, `settings`, `managers`, `teams`, `players`, `series`, `squads`), `entityKey`, `action`, `scopeTeam`, `scopeUserID`, `created` (pruned after 7 days at startup). Index: `ix_change_log_seq`.
14. **`contact_messages`**: `id` PK, `name`, `email`, `message`, `created`.
15. **`schema_version`**: `version` PK (`15`), `applied_at`.

---

## 4. Exact Specifications for All 10 UML Diagrams (+ ERD)

### 4.1 Use Case Diagram
- **Mermaid Type for Draw.io:** `flowchart LR` (with `subgraph` for System Boundary, styled actor nodes, oval/stadium use cases `([...])`, `-.->|<<include>>|` and `-.->|<<extend>>|`).
- **Actors & Inheritance:**
  - `Guest` (unauthenticated)
  - `Fan` inherits `Guest`
  - `Manager` inherits `Fan`
  - `Admin` inherits `Fan`
- **System Boundary:** `Cricket Team & Player Registry (CricketStats Pro)`
- **Use Cases by Actor & Relationships:**
  - **Guest:**
    - `View Landing Page`
    - `Submit Contact Message`
    - `Register Fan Account`
    - `Validate Manager Invitation` (`<<include>>` inside `Onboard Manager Account`)
    - `Onboard Manager Account`
    - `Log In`
  - **Fan (inherits Guest):**
    - `Log Out`
    - `Manage Own Profile & Avatar`
    - `Change Password`
    - `View Dashboard Overview`
    - `Browse Teams & Rosters`
      - `Export Roster CSV` `-.->|<<extend>>|` `Browse Teams & Rosters`
    - `Browse & Filter Players`
      - `View Player Card` `-.->|<<extend>>|` `Browse & Filter Players`
    - `Browse Series & Final Squads`
      - `Set Preferred Team` `-.->|<<extend>>|` `Browse Series & Final Squads`
      - `Export Squad CSV` `-.->|<<extend>>|` `Browse Series & Final Squads`
  - **Manager (inherits Fan):**
    - `Manage Own Team Players` (Create / Edit / Delete own-team players)
      - `Upload Player Portrait` `-.->|<<extend>>|` `Manage Own Team Players`
    - `Manage Series Squad` (own enrolled team)
      - `Save Squad Draft` `-.->|<<extend>>|` `Manage Series Squad`
      - `Submit & Lock Final Squad` `-.->|<<extend>>|` `Manage Series Squad`
      - `Validate Squad Rules (Min 11, Max 25/30, >=1 WK)` `<-.-|<<include>>|` `Submit & Lock Final Squad`
    - `View Own Team Squad Requests`
  - **Admin (inherits Fan):**
    - `Manage Teams` (Create / Edit / Delete Team)
      - `Upload Team Flag` `-.->|<<extend>>|` `Manage Teams`
    - `Manage All Players`
      - `Reassign Player Team` `-.->|<<extend>>|` `Manage All Players`
      - `Upload Player Portrait` `-.->|<<extend>>|` `Manage All Players`
    - `Manage Series & Enrolled Teams` (Create / Edit / Delete Series)
    - `View Draft & Final Squads` (Any Team)
    - `Manage Team Managers & Invitations`
      - `Invite Manager` `-.->|<<extend>>|` `Manage Team Managers & Invitations`
      - `Revoke / Reinstate / Delete Manager` `-.->|<<extend>>|` `Manage Team Managers & Invitations`
      - `Revoke Open Invitation` `-.->|<<extend>>|` `Manage Team Managers & Invitations`
    - `Manage Platform Branding` (Site Name & Logo)

---

### 4.2 Class Diagram
- **Mermaid Type for Draw.io:** `classDiagram`
- **Classes, Visibility, Types, & Methods (UML `param: Type` syntax):**
  - `User` (Base class):
    - `-id: int`
    - `-fullname: string`
    - `-email: string`
    - `-passwordHash: string`
    - `-role: UserRole` (`fan` | `manager` | `admin`)
    - `-status: AccountStatus` (`active` | `revoked`)
    - `-avatarPath: string`
    - `-preferredTeam: string`
    - `-created: DateTime`
    - `-lastLogin: DateTime`
    - `+register(fullname: string, email: string, password: string): bool`
    - `+login(email: string, password: string): Session`
    - `+logout(token: string): void`
    - `+updateProfile(fullname: string, email: string, preferredTeam: string): User`
    - `+changePassword(currentPwd: string, newPwd: string): bool`
    - `+uploadAvatar(file: ImageFile): string`
  - `Fan` (`User <|-- Fan`):
    - `+browseTeams(): List~Team~`
    - `+browsePlayers(role: string, team: string, search: string): List~Player~`
    - `+viewFinalSquad(seriesId: int, teamName: string): List~Player~`
  - `Manager` (`User <|-- Manager`):
    - `-assignedTeamName: string`
    - `+createOwnPlayer(data: PlayerDTO): Player`
    - `+updateOwnPlayer(playerId: string, data: PlayerDTO): void`
    - `+deleteOwnPlayer(playerId: string): void`
    - `+getOwnSquad(seriesId: int): SquadView`
    - `+saveSquadDraft(seriesId: int, playerIds: List~string~): SquadSubmission`
    - `+submitFinalSquad(seriesId: int, playerIds: List~string~): SquadSubmission`
  - `Admin` (`User <|-- Admin`):
    - `+createTeam(data: TeamDTO): Team`
    - `+updateTeam(teamName: string, data: TeamDTO): void`
    - `+deleteTeam(teamName: string): void`
    - `+reassignPlayer(playerId: string, targetTeam: string): void`
    - `+createSeries(name: string, type: string, teams: List~string~): Series`
    - `+updateSeries(seriesId: int, data: SeriesDTO): void`
    - `+deleteSeries(seriesId: int): void`
    - `+inviteManager(teamName: string, email: string): Invitation`
    - `+revokeManager(managerId: int): void`
    - `+reinstateManager(managerId: int): void`
    - `+updateBranding(siteName: string, logo: ImageFile): void`
  - `Session`:
    - `-tokenHash: string`
    - `-created: DateTime`
    - `-lastSeen: DateTime`
    - `-expiresAt: DateTime`
    - `-userAgent: string`
    - `+isExpired(): bool`
    - `+refreshSlidingExpiry(): void`
    - `+revoke(): void`
  - `Invitation`:
    - `-id: int`
    - `-tokenHash: string`
    - `-email: string`
    - `-createdAt: DateTime`
    - `-expiresAt: DateTime`
    - `-usedAt: DateTime`
    - `-revokedAt: DateTime`
    - `+validate(rawToken: string): bool`
    - `+consume(userId: int): void`
    - `+revoke(): void`
  - `Team`:
    - `-teamName: string`
    - `-country: string`
    - `-headCoach: string`
    - `-managerName: string`
    - `-teamType: string`
    - `-teamLogo: string`
    - `-countryLogo: string`
    - `-flagPath: string`
    - `+getRoster(): List~Player~`
    - `+uploadFlag(file: ImageFile): string`
  - `Player`:
    - `-playerID: string`
    - `-playerName: string`
    - `-playerDOB: Date`
    - `-playerNationality: string`
    - `-playerRole: PlayerRole` (`Batsman` | `Bowler` | `AllRounder` | `WicketKeeper`)
    - `-battingStyle: string`
    - `-bowlingStyle: string`
    - `-battingOrder: string`
    - `-battingPosition: BattingPosition` (`TOP_ORDER` | `MIDDLE_ORDER` | `LOWER_ORDER` | `TAIL`)
    - `-playerPic: string`
    - `-portraitPath: string`
    - `+uploadPortrait(file: ImageFile): string`
    - `+isLockedInFinalSquad(): bool`
  - `Series`:
    - `-seriesID: int`
    - `-seriesName: string`
    - `-seriesType: SeriesType`
    - `-teamsCount: int`
    - `+enrollTeam(team: Team): void`
    - `+getSubmissions(): List~SquadSubmission~`
  - `SquadSubmission`:
    - `-status: SquadStatus` (`pending` | `draft` | `final`)
    - `-updated: DateTime`
    - `-finalizedAt: DateTime`
    - `+saveDraft(players: List~Player~): void`
    - `+finalize(players: List~Player~): void`
  - `SeriesSquadPlayer`:
    - `-id: int`
    - `-isCaptain: bool`
    - `-isViceCaptain: bool`
  - `AppSetting`: `-key: string`, `-value: string`, `-updated: DateTime`
  - `ContactMessage`: `-id: int`, `-name: string`, `-email: string`, `-message: string`, `-created: DateTime`
  - `AuditLog`: `-id: int`, `-action: string`, `-target: string`, `-detail: string`, `-ip: string`, `-created: DateTime`
  - `ChangeLog`: `-seq: int`, `-entity: string`, `-entityKey: string`, `-action: string`, `-scopeTeam: string`, `-scopeUserID: int`, `-created: DateTime`
- **Key Associations & Multiplicities:**
  - `User "1" *-- "0..*" Session` (owns)
  - `Admin "1" --> "0..*" Invitation` (creates)
  - `Team "1" o-- "0..*" Player` (has roster; `ON DELETE SET NULL`)
  - `Team "1" -- "0..1" Manager` (managed by active manager)
  - `Team "1" -- "0..*" Invitation` (has invitations)
  - `Series "1" *-- "2..*" SquadSubmission` (tracks per enrolled team)
  - `Team "1" -- "0..*" SquadSubmission` (submits)
  - `SquadSubmission "1" *-- "0..30" SeriesSquadPlayer` (contains selected players; `11..25` UI / `11..30` server when `final`)
  - `Player "1" -- "0..*" SeriesSquadPlayer` (selected in)
  - `Manager "0..1" -- "0..*" SquadSubmission` (submittedBy)
  - `Admin "1" -- "0..*" AppSetting` (updates)
  - `User "0..1" -- "0..*" AuditLog` (triggers)

---

### 4.3 Object Diagram
- **Mermaid Type for Draw.io:** `classDiagram` (using `class objectName_ClassName` stereotype `<<object>>` or Draw.io UML object boxes via `flowchart`—note: in `classDiagram`, represent instance boxes with `attributeName = value` slots and no `+` prefix).
- **Verified Snapshot Instances (from live `cricket_stats.db`):**
  - `admin1 : Admin`
    - `id = 1`
    - `fullname = "System Admin Updated"`
    - `email = "admin@cricket.com"`
    - `role = "admin"`
    - `status = "active"`
  - `mgrPK : Manager`
    - `id = 2`
    - `fullname = "Pakistan Manager"`
    - `email = "manager@pakistan.com"`
    - `role = "manager"`
    - `status = "active"`
  - `fan1 : Fan`
    - `id = 3`
    - `fullname = "Saim Farooq"`
    - `email = "sflegend43@gmail.com"`
    - `role = "fan"`
    - `status = "active"`
  - `teamPK : Team`
    - `teamName = "Pakistan Cricket Team"`
    - `country = "Pakistan"`
    - `headCoach = "Mike Hesson"`
    - `teamType = "National"`
  - `teamIN : Team`
    - `teamName = "Indian Cricket Team"`
    - `country = "India"`
    - `headCoach = "Gautam Gambhir"`
    - `teamType = "National"`
  - `player1 : Player`
    - `playerID = "P0004342B"`
    - `playerName = "Shaheen Afridi"`
    - `playerDOB = "2000-04-06"`
    - `playerRole = "Bowler"`
    - `battingStyle = "Left-Hand"`
    - `bowlingStyle = "Left-arm Fast"`
    - `battingPosition = "TAIL"`
  - `player2 : Player`
    - `playerID = "P75AF86F9"`
    - `playerName = "Mohammad Rizwan"`
    - `playerDOB = "1992-06-01"`
    - `playerRole = "WicketKeeper"`
    - `battingStyle = "Right-Hand"`
    - `battingPosition = "TOP_ORDER"`
  - `series67 : Series`
    - `seriesID = 67`
    - `seriesName = "Asia Champions Trophy 2026"`
    - `seriesType = "Bilateral"`
    - `teamsCount = 2`
  - `subPK : SquadSubmission`
    - `status = "final"`
    - `finalizedAt = "2026-10-25 19:46:26"`
  - `subIN : SquadSubmission`
    - `status = "pending"`
    - `finalizedAt = null`
- **Valid Links Only (matching Class Diagram associations):**
  - `mgrPK` --- `teamPK` (manages)
  - `teamPK` --- `player1`, `teamPK` --- `player2` (roster)
  - `series67` --- `subPK`, `series67` --- `subIN` (submissions)
  - `teamPK` --- `subPK`, `teamIN` --- `subIN` (for team)
  - `subPK` --- `player1`, `subPK` --- `player2` (via `SeriesSquadPlayer` links)
  - `admin1` --- `series67` (created/manages)

---

### 4.4 Component Diagram
- **Mermaid Type for Draw.io:** `flowchart LR` (with `<<component>>` labels, Provided `(( ))` / Required interfaces, and subgraphs for Client vs Backend).
- **Components & Provided/Required Interfaces:**
  1. **`FrontendWebUI`** (`<<component>>`): 11 HTML pages + `navbar.js` + `shell.js` + page controllers (`login.js`, `signup.js`, `logic.js`, `players.js`, `teams.js`, `roster.js`, `series.js`) + `localStorage`.
     - Requires: `IAuthAPI`, `IRegistryAPI`, `ISquadAPI`, `IAdminAPI`, `IRealtimeEvents`
  2. **`FlaskAPIGateway`** (`<<component>>` — `app.py`): HTTP routing, static asset allowlist (`serve_file`), JSON serialization.
     - Provides: `IAuthAPI`, `IRegistryAPI`, `ISquadAPI`, `IAdminAPI`, `IRealtimeEvents`
     - Requires: `IRBACSecurity`, `IMediaPipeline`, `IDatabaseAccess`
  3. **`RBACSecurityMiddleware`** (`<<component>>` — `rbac.py`): Deny-by-default `@app.before_request`, `@access` policy enforcement, startup `assert_rbac_policies()`, SHA-256 Bearer session resolver, in-memory rate throttler, `write_txn()` (`BEGIN IMMEDIATE`), `record_audit()`, `record_change()`.
     - Provides: `IRBACSecurity`
     - Requires: `IDatabaseAccess`
  4. **`SquadWorkflowEngine`** (`<<component>>` — `app.py` lines 939–1389): `save_squad()`, `can_view_squad()`, draft/final validation, privacy gating.
     - Provides: `ISquadAPI`
     - Requires: `IDatabaseAccess`, `IRBACSecurity`
  5. **`MediaProcessingPipeline`** (`<<component>>` — `media.py`): Extension allowlist (blocks SVG), 3 MB check, Pillow verify/EXIF-strip/resize, disk storage.
     - Provides: `IMediaPipeline`
     - Requires: `IFileStorage`
  6. **`RealtimeOutboxService`** (`<<component>>` — `app.py` lines 1392–1520): Single-use 30s SSE `EVENT_TICKETS`, `/api/events` SSE generator, `/api/changes` polling fallback filtered by `scopeTeam`/`scopeUserID`/`role`.
     - Provides: `IRealtimeEvents`
     - Requires: `IDatabaseAccess`
  7. **`MigrationsEngine`** (`<<component>>` — `migrations.py`): Startup schema v1–v15 migrations, triggers, and indexes.
     - Requires: `IDatabaseAccess`
  8. **`SQLiteDatabase`** (`<<component>>` — `cricket_stats.db`): WAL mode, foreign keys ON, 15 tables + 2 triggers.
     - Provides: `IDatabaseAccess`
  9. **`LocalMediaStorage`** (`<<component>>` — `images/uploads/*`, `Players Pics/*`): Processed PNG/JPG assets.
     - Provides: `IFileStorage`

---

### 4.5 Deployment Diagram
- **Mermaid Type for Draw.io:** `flowchart TB` (nested `subgraph` nodes with `<<device>>`, `<<executionEnvironment>>`, `<<artifact>>`, and node-to-node edges labeled with protocols).
- **Nodes & Artifacts:**
  - **Node 1:** `<<device>> Client Workstation / Mobile`
    - `<<executionEnvironment>> Web Browser (Chrome / Edge)`
      - `<<artifact>> HTML5 / CSS3 / Vanilla JS Pages`
      - `<<artifact>> localStorage (cricketToken, cricketUser, cricketRememberEmail)`
  - **Node 2:** `<<device>> Application Server (localhost / 127.0.0.1:5001)`
    - `<<executionEnvironment>> Python 3.14.2 + Flask 3.1.2 / Werkzeug 3.1.4`
      - `<<artifact>> app.py`
      - `<<artifact>> rbac.py`
      - `<<artifact>> migrations.py`
      - `<<artifact>> media.py (Pillow 13.0.0)`
    - `<<executionEnvironment>> Local File System`
      - `<<artifact>> cricket_stats.db (SQLite 3.50.4, WAL)`
      - `<<artifact>> images/uploads/ (avatars, players, teams, flags, branding)`
      - `<<artifact>> Players Pics/ (player portraits)`
  - **Node 3 (External):** `<<device>> External CDN Hosts`
    - `<<artifact>> Google Fonts (Inter, Archivo, Cabinet Grotesk)`
    - `<<artifact>> FlagCDN (fallback flag PNGs)`
- **Node-to-Node Communication Paths:**
  - `Client Workstation` <-->|"<<HTTP / JSON / SSE (:5001)>>"| `Application Server`
  - `Client Workstation` -->|"<<HTTPS>>"| `External CDN Hosts`
  - `Flask Execution Environment` <-->|"<<SQLite3 / WAL + Local Disk I/O>>"| `Local File System`

---

### 4.6 Sequence Diagrams (8 Core Standard Diagrams)
> **Rule:** Never draw `● 1 : start`! Actors start directly. Put `[guard]` on every `alt`/`opt`/`loop`. Keep activations continuous.

1. **`sd User Login & Session Creation`**
   - Participants: `Actor : User`, `:login.js`, `:rbac.py (Middleware)`, `:app.py (/api/login)`, `:SQLiteDB`
   - Flow: User submits email + password -> `login.js` validates non-empty & email format -> `POST /api/login` -> `rbac.py` resolves `@access(public=True)` -> `is_throttled("login_ip_email", 6/60s)` -> `alt [throttled]` return `429 Too many failed login attempts`; `[not throttled]` query `users` by email -> `alt [user missing OR bad password hash]` return `401 Invalid credentials`; `[status == 'revoked']` return `401 Account has been revoked`; `[valid & active]` `reset_throttle()`, `UPDATE users.lastLogin`, `create_session()` (SHA-256 of `token_urlsafe(32)`, 7d expiry), `record_audit('LOGIN_SUCCESS')` -> return `200 {token, user}` -> `login.js` saves `cricketUser` & `cricketToken` in `localStorage` -> redirect `index.html`.
2. **`sd Public Fan Registration`**
   - Participants: `Actor : Guest`, `:signup.js`, `:app.py (/api/register)`, `:SQLiteDB`
   - Flow: Guest fills `fullname`, `email`, `password` (8–128), `confirm` -> `signup.js` validates match & length >= 8 -> `POST /api/register` -> `is_throttled("reg_ip", 5/60s)` -> `alt [throttled]` `429`; `[email exists]` `409`; `[valid]` hash password (`pbkdf2:sha256`), `INSERT INTO users (role='fan', teamName=NULL, status='active')` (explicitly ignores any injected `role`/`isAdmin`/`adminKey`), `record_audit('USER_REGISTER')`, `record_change('users', 'created')` -> `200 {success: true}` -> redirect `login.html`.
3. **`sd Manager Invitation & Onboarding`**
   - Participants: `Actor : Admin`, `:admin.html`, `:app.py`, `Actor : InvitedManager`, `:register-manager.html`, `:SQLiteDB`
   - Part A (Invite): Admin selects team + email -> `POST /api/admin/managers/invite` (Admin only) -> auto-revoke expired open invites -> check no active manager (`409`), no open invite (`409`), email unused (`409`) -> store SHA-256 token (`+3 days` expiry), `record_audit('MANAGER_INVITE')`, `record_change('managers', 'invited')` -> `201 {token, inviteLink}`.
   - Part B (Onboard): InvitedManager opens `register-manager.html?token=...` -> `GET /api/invitations/<token>` -> `alt [invalid/used/revoked/expired]` `404/410`; `[valid]` return masked email + `teamName` -> Manager submits `fullname` + `password` -> `POST /api/register/manager` -> atomic single-use `UPDATE invitations SET usedAt = datetime('now') WHERE id=? AND usedAt IS NULL AND revokedAt IS NULL` -> `INSERT INTO users (role='manager', teamName=inv.teamName)` -> `create_session()` -> `201 {token, user}`.
4. **`sd Manager Revoke, Reinstate & Delete Lifecycle`**
   - Participants: `Actor : Admin`, `:admin.html`, `:app.py`, `:SQLiteDB`
   - Flows (`alt` by action):
     - `[Revoke]`: `POST /api/admin/managers/<id>/revoke` -> `UPDATE users SET status='revoked'` + `DELETE FROM sessions WHERE userID=?` (kills active sessions immediately) -> `record_audit` + `record_change` -> `200`.
     - `[Reinstate]`: `POST /api/admin/managers/<id>/reinstate` -> check `uq_one_active_manager_per_team` conflict (`409` if team already occupied) -> `UPDATE users SET status='active'` -> `200`.
     - `[Delete]`: `DELETE /api/admin/managers/<id>` -> null FKs (`invitations.usedBy`, `SquadSubmission.submittedBy`, `users.createdBy`), `DELETE FROM sessions`, `DELETE FROM users` -> `200`.
5. **`sd Manage Players & Portrait Upload (Admin / Manager)`**
   - Participants: `Actor : Admin/Manager`, `:players.js`, `:rbac.py`, `:app.py`, `:media.py`, `:SQLiteDB`
   - Create: `POST /api/players` -> `alt [Manager]` force `target_team = g.user.teamName` & team country; `[Admin]` allow chosen team or free agent -> `INSERT INTO Players` -> `201 {playerID}` -> `opt [portrait file selected]` `POST /api/players/<pid>/portrait` -> `media.py` validates & saves -> `UPDATE Players.portraitPath, playerPic`.
   - Update: `PUT /api/players/<pid>` -> strip `teamName`/`country`/`playerNationality` if Manager -> `UPDATE Players WHERE playerID=? AND <player_scope>` (`403` if other team).
   - Delete: `DELETE /api/players/<pid>` -> check `SquadSubmission.status = 'final'` (`409 Player is locked in a finalized squad`) -> delete `SeriesSquadPlayers` & `Players` within `player_scope`.
6. **`sd Manage Teams & Flag Upload (Admin Only)`**
   - Participants: `Actor : Admin`, `:teams.js`, `:app.py`, `:media.py`, `:SQLiteDB`
   - Create (`POST /api/teams` -> `201`), Update (`PUT /api/teams/<name>` -> `200`), Flag Upload (`POST /api/teams/<name>/flag` -> `media.py` `kind='flag'` -> `UPDATE Team.flagPath, countryLogo`), Delete (`DELETE /api/teams/<name>` -> check blockers in `SeriesTeams`, `Squad`, `users`, `invitations` -> `alt [blocked]` `409`; `[clear]` `DELETE FROM Team` -> `200`).
7. **`sd Create / Update Series (Admin Only)`**
   - Participants: `Actor : Admin`, `:series.js`, `:app.py`, `:SQLiteDB`
   - Admin fills `seriesName`, `seriesType`, selects teams (`series.js` enforces `SERIES_RULES` min/max) -> `POST /api/series` -> server validates `len(distinct teams) >= 2` (`400`) & all teams exist (`404`) -> `INSERT INTO Series`, `INSERT INTO SeriesTeams`, `INSERT INTO SquadSubmission (status='pending')` for each enrolled team -> `record_audit` + `record_change` -> `200 {seriesID}`.
8. **`sd Series Squad Draft & Final Submission (Manager)`**
   - Participants: `Actor : Manager`, `:series.js`, `:app.py`, `:SQLiteDB`
   - Open Modal: `GET /api/series/<id>/squad/own` -> verify enrolled (`403` if not) -> return team roster, `selectedIDs`, `status`, `isLocked`.
   - Draft Save: Manager toggles up to `25` players -> clicks Save Draft -> `PUT /api/series/<id>/squad/own` -> `save_squad(..., final=False)` checks `<= 30`, team ownership, not locked (`409`) -> replaces `SeriesSquadPlayers` (checked by DB triggers `trg_squad_player_in_team` & `trg_squad_not_locked`) -> upserts `SquadSubmission.status = 'draft'` -> `record_change(..., scope_team=team)` -> `200`.
   - Final Submit: Manager clicks Submit & Lock -> `series.js` checks `>= 11` players and `>= 1 WicketKeeper` -> `window.confirm()` -> `POST /api/series/<id>/squad/own/submit` -> `save_squad(..., final=True)` checks `>= 11` (`400`), `<= 30`, team ownership, not locked (`409`) -> `INSERT SeriesSquadPlayers` -> `SquadSubmission.status = 'final'`, `finalizedAt = now` -> `record_change(..., scope_team=None)` (now public!) -> `200`.
9. **`sd View Squad Privacy Gate & Real-Time SSE/Polling Sync`**
   - View Squad: `User` opens `#squadViewModal` -> `GET /api/series/<id>/teams/<team>/squad` -> `can_view_squad(user, team, sub_status)` -> `alt [admin OR status=='final' OR owning manager]` return full `squad`; `[draft/pending for fan or rival manager]` return `squad: []` + `"Squad is private while in draft state."`.
   - SSE / Polling: `POST /api/events/ticket` (returns 30s single-use ticket) -> `GET /api/events?ticket=...` opens SSE stream polling `change_log` every `1s` filtering by `role`/`scopeTeam`/`scopeUserID` (with `GET /api/changes?since=<seq>` polling fallback).

---

### 4.7 Communication (Collaboration) Diagrams
- **Mermaid Type for Draw.io:** `flowchart LR` (or `LR`/`TB` with participant rectangles `:Actor`, `:Frontend`, `:FlaskAPI`, `:RBAC`, `:SQLiteDB` — NO `initialize` or `end` boxes — and numbered bidirectional edges `1: ...`, `1.1: ...`, `1.2: ...`).
- **Diagrams to Generate (mirroring Section 4.6 with Dewey numbering):**
  1. **User Login:** `:Guest` --`1: submit credentials`--> `:login.js` --`1.1: POST /api/login`--> `:app.py` --`1.2: check throttle & verify hash`--> `:rbac.py` --`1.3: SELECT user & INSERT session`--> `:SQLiteDB` --`1.4: return tokenHash`--> `:rbac.py` --`1.5: return 200 {token, user}`--> `:login.js` --`1.6: redirect index.html`--> `:Guest`
  2. **Manager Onboarding:** `:Admin` -> `:admin.html` -> `:app.py (/invite)` -> `:SQLiteDB` (stores invite) AND `:InvitedManager` -> `:register-manager.html` -> `:app.py (/invitations/<token> & /register/manager)` -> `:SQLiteDB` (atomic `usedAt` + insert user + create session).
  3. **Manage Players:** `:Admin/Manager` -> `:players.js` -> `:rbac.py` -> `:app.py` -> `:media.py` / `:SQLiteDB` (with return responses back to `:players.js` and `:Admin/Manager`).
  4. **Squad Draft & Final Submit:** `:Manager` --`1: open selector`--> `:series.js` --`1.1: GET /squad/own`--> `:app.py` --`1.2: query roster & status`--> `:SQLiteDB`; then `:Manager` --`2: submit squad`--> `:series.js` --`2.1: validate 11..25 & WK`--> `:series.js` --`2.2: POST /squad/own/submit`--> `:app.py` --`2.3: BEGIN IMMEDIATE + trigger checks`--> `:SQLiteDB` --`2.4: status='final'`--> `:app.py` --`2.5: 200 Locked`--> `:series.js`.
  5. **View Squad (Privacy Gate):** `:Fan/Manager/Admin` -> `:series.js` -> `:app.py` -> `:rbac/can_view_squad` -> `:SQLiteDB` -> conditional response (`squad[]` or private message).

---

### 4.8 Activity Diagrams (With Swimlanes & Empty Decision Diamonds)
- **Mermaid Type for Draw.io:** `flowchart TD` with `subgraph` swimlanes (`Actor` | `Browser UI` | `Flask API & RBAC` | `Database / Disk`), `(( ))` / `([ ])` Start & End nodes, empty diamond `{ }` decision nodes with `[guard]` labels on outgoing arrows.
- **Core Activity Workflows:**
  1. **Login & Session Validation Flow:**
     - `User` enters credentials -> `login.js` validates format -> `{valid?}` `[invalid]` shows inline error -> loops back to enter credentials (or user exits).
     - `[valid]` -> `Flask API` checks `is_throttled` -> `{throttled?}` `[yes]` return `429` -> end/retry.
     - `[no]` -> `DB` fetches user by email -> `{hash matches & active?}` `[no / revoked]` return `401` -> show error -> end/retry.
     - `[yes]` -> `DB` updates `lastLogin`, inserts SHA-256 session (`+7d`), writes `audit_log` -> `Browser UI` stores `cricketToken` & `cricketUser` in `localStorage` -> redirects `index.html`.
  2. **Manager Invitation & Registration Flow:**
     - Swimlanes: `Admin` | `Invited Manager` | `Flask API` | `SQLite DB`
     - Admin selects team & email -> `API` auto-revokes expired open invites -> checks `{active manager exists OR open invite exists OR email in users?}` -> `[yes]` returns `409 Conflict` -> `[no]` inserts SHA-256 invite (`+3d`) & returns URL -> Admin shares link -> Invited Manager opens link -> `API` validates token `{exists AND unused AND unrevoked AND not expired?}` -> `[no]` shows error card (`404`/`410`) -> `[yes]` Manager enters name & password -> `API` atomically sets `usedAt`, inserts `manager` user, creates session -> redirects `index.html`.
  3. **Series Squad Selection & Finalization Flow:**
     - Swimlanes: `Manager` | `series.js UI` | `Flask API` | `SQLite DB (Triggers)`
     - Manager opens `#squadSelectModal` -> `GET /squad/own` -> `{isLocked == true?}` `[yes]` show read-only locked message -> end.
     - `[no]` -> Manager selects players (UI blocks >25) -> chooses `{Save Draft OR Submit Final?}`:
       - `[Save Draft]` -> `PUT /squad/own` -> `API` checks `<=30`, team membership, not `final` -> `DB` triggers verify ownership & unlocked -> saves `SeriesSquadPlayers` + sets `SquadSubmission.status='draft'` -> done.
       - `[Submit Final]` -> UI checks `{count >= 11 AND >= 1 WK?}` -> `[no]` toast error & allow editing; `[yes]` `window.confirm()` -> `{confirmed?}` `[no]` return to editing; `[yes]` `POST /squad/own/submit` -> `API` checks `>=11`, `<=30`, membership, not `final` -> `DB` atomic txn + triggers -> sets `status='final'`, `finalizedAt=now` -> UI shows locked view.
  4. **Player Create / Edit / Delete + Portrait Pipeline:**
     - Swimlanes: `Admin or Manager` | `players.js` | `Flask API & media.py` | `SQLite DB & Disk`
     - Checks role scope (`Manager` locked to own `teamName`), portrait upload checks extension (`.png/.jpg/.jpeg/.webp`, no SVG) & size (`<= 3 MB`), Pillow verify & EXIF strip, and on Delete checks `{locked in final SquadSubmission?}` (`[yes]` `409 Conflict`; `[no]` deletes).

---

### 4.9 State Machine Diagrams (True Entity Lifecycles)
- **Mermaid Type for Draw.io:** `stateDiagram-v2`
- **5 True Entity State Machines:**
  1. **`SquadSubmission` Lifecycle** (Composite key: `(seriesID, teamName)`):
     - `[*] --> Pending` : Admin creates Series (`create_series`) or adds team (`update_series`) / `status = 'pending'`
     - `Pending --> Draft` : `saveDraft(playerIDs)` `[0 <= count <= 30 AND ownedByTeam]` / update `SeriesSquadPlayers`, `updated = now`
     - `Pending --> Final` : `submitFinal(playerIDs)` `[11 <= count <= 30 (UI <=25, >=1 WK) AND ownedByTeam]` / set `finalizedAt = now`
     - `Draft --> Draft` : `saveDraft(playerIDs)` `[0 <= count <= 30 AND ownedByTeam]` / replace `SeriesSquadPlayers`
     - `Draft --> Final` : `submitFinal(playerIDs)` `[11 <= count <= 30 (UI <=25, >=1 WK) AND ownedByTeam]` / set `finalizedAt = now`
     - `Final --> [*]` : Terminal locked state (DB trigger `trg_squad_not_locked` aborts any insert; no unlock exists; only deleted via cascade if Team/Series deleted)
  2. **`Invitation` Lifecycle**:
     - `[*] --> Open` : `inviteManager(team, email)` `[no active manager AND no open invite]` / `expiresAt = now + 3 days`
     - `Open --> Used` : `registerManager(token)` `[now <= expiresAt]` / atomic `usedAt = now`, `usedBy = user.id`
     - `Open --> Revoked` : `revokeInvitation(id)` / `revokedAt = now`
     - `Open --> Expired` : `timeElapsed` `[now > expiresAt]`
     - `Expired --> Revoked` : `inviteManager(team, ...)` / auto-revoke stale invite
     - `Used --> [*]`, `Revoked --> [*]`
  3. **`ManagerAccount` (`users` where `role='manager'`) Lifecycle**:
     - `[*] --> Active` : `registerManager(token)` / `status = 'active'`
     - `Active --> Revoked` : `revokeManager(id)` / `status = 'revoked'`, delete all `sessions`
     - `Revoked --> Active` : `reinstateManager(id)` `[no other active manager for teamName]` / `status = 'active'`
     - `Active --> Deleted` : `deleteManager(id)` / null FKs, delete sessions & user row
     - `Revoked --> Deleted` : `deleteManager(id)` / null FKs, delete sessions & user row
     - `Deleted --> [*]`
  4. **`Session` Lifecycle**:
     - `[*] --> Active` : `login()` or `registerManager()` / `expiresAt = now + 7 days`
     - `Active --> Active` : `resolve_session()` `[lastSeen < now - 1h AND user.status == 'active']` / sliding `expiresAt = now + 7 days`, `lastSeen = now`
     - `Active --> Revoked` : `logout()` OR `changePassword()` (other sessions) OR `revokeManager()` / `DELETE FROM sessions`
     - `Active --> Expired` : `resolve_session()` `[now > expiresAt]` / `DELETE FROM sessions`
     - `Revoked --> [*]`, `Expired --> [*]`
  5. **`Player` Team Assignment & Lock Lifecycle**:
     - `[*] --> FreeAgent` : `createPlayer(teamName=NULL)` (Admin)
     - `[*] --> AssignedToTeam` : `createPlayer(teamName)` (Admin or Manager)
     - `AssignedToTeam --> FreeAgent` : `deleteTeam(teamName)` (`ON DELETE SET NULL` if team deleted when unblocked)
     - `FreeAgent --> AssignedToTeam` : `reassignPlayer(pid, targetTeam)` (Admin)
     - `AssignedToTeam --> AssignedToTeam` : `reassignPlayer(pid, targetTeam)` `[not in any final squad]` (Admin)
     - `AssignedToTeam --> LockedInFinalSquad` : `submitFinal()` (team squad finalized)
     - `LockedInFinalSquad --> LockedInFinalSquad` : `deletePlayer()` or `reassignPlayer()` `[blocked -> 409 Conflict]`
     - `FreeAgent --> [*]` : `deletePlayer()` (Admin)
     - `AssignedToTeam --> [*]` : `deletePlayer()` (Admin or owning Manager)

---

### 4.10 Package Diagram
- **Mermaid Type for Draw.io:** `flowchart TB` (nested `subgraph` packages with `-.->|<<import>>|` or `-.->` dependency arrows pointing **Consumer -> Provider**, zero circular dependencies).
- **Packages & Contents:**
  - **`PresentationLayer`** (`<<package>>`)
    - `PublicViews`: `landing.html`, `login.html`, `signup.html`, `register-manager.html`, `login.js`, `signup.js`
    - `AppViews`: `index.html`, `players.html`, `teams.html`, `roster.html`, `series.html`, `admin.html`, `profile.html`, `logic.js`, `players.js`, `teams.js`, `roster.js`, `series.js`
    - `SharedNavigation`: `navbar.js`, `shell.js`, `app.css`, `navbar.css`, `series.css`, `login.css`
  - **`ApplicationLayer`** (`<<package>>`)
    - `APIRoutes` (`app.py`: Auth, Teams, Players, Series, Squads, Admin, Stats, Contact, SSE/Changes)
    - `RBACAndSecurity` (`rbac.py`: `@access`, `setup_rbac`, `assert_rbac_policies`, session tokens, throttling, `write_txn`, audit/change loggers)
    - `MediaPipeline` (`media.py`: Pillow validation, EXIF strip, resize)
  - **`DataLayer`** (`<<package>>`)
    - `SchemaMigrations` (`migrations.py`: v1–v15, triggers, partial indexes)
    - `SQLitePersistence` (`cricket_stats.db`: 15 tables)
    - `MediaFileStore` (`images/uploads/*`, `Players Pics/*`)
  - **`VerificationLayer`** (`<<package>>`)
    - `RBACTests` (`tests/test_rbac_constraints.py`)
- **Clean Directed Dependencies (No Cycles):**
  - `PublicViews` -.->|<<import>>| `SharedNavigation`
  - `AppViews` -.->|<<import>>| `SharedNavigation`
  - `PresentationLayer` -.->|<<HTTP / JSON>>| `APIRoutes`
  - `APIRoutes` -.->|<<import>>| `RBACAndSecurity`
  - `APIRoutes` -.->|<<import>>| `MediaPipeline`
  - `APIRoutes` -.->|<<import>>| `SchemaMigrations`
  - `RBACAndSecurity` -.->|<<import>>| `SQLitePersistence`
  - `SchemaMigrations` -.->|<<import>>| `SQLitePersistence`
  - `MediaPipeline` -.->|<<import>>| `MediaFileStore`
  - `RBACTests` -.->|<<import>>| `APIRoutes`
  - `RBACTests` -.->|<<import>>| `RBACAndSecurity`

---

### 4.11 Bonus: Entity-Relationship Diagram (ERD)
- **Mermaid Type for Draw.io:** `erDiagram`
- **Relationships & Cardinalities (matching Section 3 DDL exactly):**
  - `Team ||--o{ Players : "has roster (SET NULL)"`
  - `Team ||--o{ users : "assigned manager"`
  - `Team ||--o{ invitations : "receives invites"`
  - `Team ||--o{ SeriesTeams : "enrolled in"`
  - `Series ||--|{ SeriesTeams : "includes (>=2)"`
  - `Series ||--|{ SquadSubmission : "tracks"`
  - `Team ||--o{ SquadSubmission : "submits"`
  - `SquadSubmission ||--o{ SeriesSquadPlayers : "contains (0..30)"`
  - `Players ||--o{ SeriesSquadPlayers : "selected in"`
  - `users ||--o{ sessions : "authenticates (CASCADE)"`
  - `users ||--o{ invitations : "createdBy / usedBy"`
  - `users ||--o{ SquadSubmission : "submittedBy"`
  - `users ||--o{ app_settings : "updatedBy"`
  - `users ||--o{ users : "createdBy"`
  - `Team ||--o| Squad : "legacy squad (CASCADE)"`
  - Standalone logging/metadata tables: `audit_log`, `change_log`, `contact_messages`, `schema_version`

---

## 5. Copy-Paste Prompt to Give Claude for Generating Draw.io Mermaid Code

Copy the prompt below along with this `diagramdetail.md` file when asking Claude for Mermaid code:

> Using `diagramdetail.md`, generate clean, standard UML 2.5 **Mermaid** code (compatible with Draw.io `Arrange -> Insert -> Advanced -> Mermaid`) for the **[INSERT DIAGRAM NAME, e.g., Use Case Diagram / Class Diagram / Sequence Diagram #8 / State Machine Diagram / etc.]**.
> Strictly follow every rule in Section 0 of `diagramdetail.md`:
> - Use ONLY verified entities, routes, fields, guards, and states from `diagramdetail.md`.
> - Do NOT invent legacy tables (`Matches`, `BallByBall`, `notifications`) or invalid UML constructs (`<<depend>>`, `● 1:start`, `initialize`/`end` boxes, UI button-clicks as states, raw FKs in domain classes, or `n` multiplicity).
> - Output ONLY valid Mermaid code blocks ready to paste directly into Draw.io, with clear labels and clean layout.
