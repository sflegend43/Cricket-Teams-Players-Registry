# Complete UML & Mermaid Blueprint: Cricket Team & Player Registry (`CricketStats Pro`)

> **Purpose of this file:** A complete, code-verified engineering specification **plus ready-to-paste Draw.io Mermaid code** for all **10 standard UML 2.5 diagrams + ERD** of the **Cricket Team & Player Registry (`CricketStats Pro`)** project.
> You can paste the Mermaid blocks directly into **Draw.io** (`Arrange -> Insert -> Advanced -> Mermaid...`) **or** hand this entire file to Claude to generate/customize any diagram without inventing legacy features or making non-standard UML errors.

---

## 0. Strict UML 2.5 & Software-House Rules Enforced Here

1. **Consistent System Name:** Always **`Cricket Team & Player Registry (CricketStats Pro)`**.
2. **Zero Legacy / Phantom Features:** Do **NOT** include `Matches`, `BallByBall`, `PlayingXI`, `MatchState`, `Venue`, `Umpire`, `notifications` (dropped in migration v14), `Squad` (dormant legacy table), `rankings.html`, `records.html`, `stats.html`, `transitions.js`, `auth.js`, `enhance.js`, `Main.dc.html`, `captain/vice-captain UI`, `series dates/status/format`, or `submission deadlines`.
3. **Use Case Rules:** Verb + Noun use cases only; actors use Generalization (`Guest <|-- Fan`, `Fan <|-- Manager`, `Fan <|-- Admin`); only `«include»` (base `-.->` included) and `«extend»` (extension `-.->` base); **never** `«depend»` and **never** wire every use case to `Log In`.
4. **Class Diagram Rules:** PascalCase singular names; `-` private attributes; `+` public methods with `param: Type` UML order; standard multiplicities (`0..1`, `1`, `0..*`, `1..*`, never `n`); associations replace duplicate raw FKs.
5. **Object Diagram Rules:** `objectName : ClassName` matching exact Class Diagram casing; `attributeName = value` slots (no `+` or `:`); links only where Class Diagram associations exist.
6. **Component & Deployment Rules:** Software modules (`«component»`) wired via Provided/Required interfaces (never domain nouns/actors); Deployment connects **Node-to-Node** (`«device»`, `«executionEnvironment»`, `«artifact»`) with protocol labels.
7. **Sequence & Communication Rules:** No `● 1 : start` dot in Sequence diagrams; no fake `initialize` / `end` boxes in Communication diagrams; `[guard]` on every `alt`/`opt`/`loop`; continuous activation bars; Dewey decimal numbering (`1`, `1.1`, `1.2`, `2`) in Communication diagrams.
8. **Activity & State Rules:** Activity diagrams use **Swimlanes** and empty decision diamonds `{ }` with `[guard]` on outgoing arrows; State Machine diagrams model **entity lifecycles** (states = nouns/adjectives; transitions = `event [guard] / action`), never UI button-click flowcharts.
9. **Package Diagram Rules:** Layered/subsystem packages; dependency arrows point **Consumer `-.->` Provider** (`«import»`), zero cycles, never `«depends»`.

---

## 1. Verified Codebase & Architecture Facts

### 1.1 Tech Stack & Runtime
- **Language / Framework:** Python `3.14.2`, Flask `3.1.2`, Werkzeug `3.1.4`, Pillow `13.0.0`, pytest `9.1.1`
- **Database:** SQLite `3.50.4` (`cricket_stats.db`, schema **v15**, `PRAGMA journal_mode = WAL`, `PRAGMA foreign_keys = ON`, `PRAGMA busy_timeout = 5000`)
- **Server:** `127.0.0.1:5001` (`app.run(port=5001, debug=True)` via `app.py`; Windows restart loop in `Start_App.bat`)
- **Rendering Model:** Static HTML5 + CSS3 + Vanilla ES6+ JS (no Jinja2 templates). `app.py` (`static_folder=None`) serves `.html` and public assets via `serve_file()` against `PUBLIC_ASSET_EXTENSIONS`.
- **External Resources:** Google Fonts (`Inter`, `Archivo`, `Cabinet Grotesk`) and FlagCDN (`https://flagcdn.com/...`) fallback for flags.

### 1.2 Backend Modules (4 Active Python Files)
| Module | Lines | Responsibilities |
|---|---:|---|
| `app.py` | 1,598 | 18 page/static routes + 52 `/api/` endpoints, series/squad workflow (`save_squad`, `can_view_squad`), SSE `EVENT_TICKETS` & `/api/events`, `/api/changes` polling, `serve_file()` asset allowlist |
| `rbac.py` | 310 | Deny-by-default `@app.before_request`, `@access(*roles, public=...)`, startup `assert_rbac_policies()`, SHA-256 Bearer session tokens (`secrets.token_urlsafe(32)`, 7-day sliding expiry >1h), `LOGIN_ATTEMPTS` in-memory throttler, `write_txn()` (`BEGIN IMMEDIATE`), `ApiError`, validators (`str_field`, `email_field`, `password_field`), `record_audit()`, `record_change()` |
| `migrations.py` | 400 | Incremental migrations `v1`–`v15`, CHECK constraints, partial unique indexes, DB triggers (`trg_squad_player_in_team`, `trg_squad_not_locked`) |
| `media.py` | 112 | `process_and_save_image()`: `.png/.jpg/.jpeg/.webp` only (SVG blocked), `<= 3 MB`, Pillow `verify()`, EXIF strip via re-encode, aspect-preserving resize (`512x512` avatar/team/branding, `600x800` player/player_pic, `400x300` flag) |

### 1.3 Frontend Pages & Active JS Controllers (11 HTML + 8 JS)
- **Public (`navbar.js` `data-variant="public"`):**
  - `landing.html` (`/`, `/landing`) -> `#contactModal` (`POST /api/contact`)
  - `login.html` -> `login.js` (`POST /api/login`, `cricketRememberEmail`, password toggle)
  - `signup.html` -> `signup.js` (`POST /api/register`, min 8 chars + confirm match)
  - `register-manager.html` -> inline JS (`GET /api/invitations/<token>`, `POST /api/register/manager`)
- **Authenticated (`cricketUser` guard + `shell.js` + `navbar.js` `data-variant="app"`):**
  - `index.html` (`/dashboard`) -> `logic.js` (`GET /api/stats/overview`, `#squadsModal`, `#seriesModal`)
  - `players.html` -> `players.js` (search, team/role filters, `#playerCardModal`, `#addModal`, `#editModal`, `#deleteModal`, portrait upload)
  - `teams.html` -> `teams.js` (team cards, `#addTeamModal`, `#editTeamModal`, `#deleteTeamModal`, `/api/upload`)
  - `roster.html` (`/roster`, `/teams/<name>/roster`) -> `roster.js` (unified roster table, role pills, featured player, CSV export)
  - `series.html` -> `series.js` (series cards, `preferredTeam` pinning for Fans, `#seriesFormModal`, `#deleteSeriesModal`, `#squadSelectModal`, `#squadViewModal`, CSV copy)
  - `admin.html` -> inline JS (Admin only: manager coverage KPIs, invite manager, revoke/reinstate/delete manager, revoke invite, platform branding)
  - `profile.html` -> inline JS (`GET/PUT /api/me`, `PUT /api/me/password`, `POST/DELETE /api/me/avatar`)

---

## 2. Complete API Endpoint & Validation Matrix (Verified from `app.py` & `rbac.py`)

### 2.1 Auth, Profile & Branding Endpoints
| Method | Route | `@access` Policy | Key Rules / Validations / Responses |
|---|---|---|---|
| `POST` | `/api/register` | `public=True` | Throttled `5/60s` per IP (`429`); checks unique email (`409`); password `8–128` chars (`400`); forces `role='fan'`, `teamName=NULL`, `status='active'`; writes `audit_log` + `change_log`; returns `200` |
| `POST` | `/api/login` | `public=True` | Throttled `6/60s` per IP+email (`429`); verifies Werkzeug hash (`401 Invalid credentials`); checks `status=='active'` (`401 Account has been revoked`); updates `lastLogin`, creates SHA-256 session (`+7d`), writes `audit_log`; returns `200 {token, user}` |
| `POST` | `/api/logout` | `fan, manager, admin` | Deletes session by SHA-256 `tokenHash`; returns `200` |
| `GET` | `/api/me`, `/api/auth/me` | `fan, manager, admin` | Returns `public_user(g.user)` (`200`) |
| `PUT` | `/api/me` | `fan, manager, admin` | Rejects `role`, `teamName`, `status` with `400`; validates optional `preferredTeam` against `Team` (`404`); updates `fullname`/`email`/`preferredTeam`; returns `200 {success, user}` |
| `PUT` | `/api/me/password` | `fan, manager, admin` | Verifies `currentPassword` (`400`); hashes `newPassword` (`pbkdf2:sha256`); revokes all OTHER sessions (`revoke_all_sessions`); writes `audit_log`; returns `200` |
| `POST` / `DELETE` | `/api/me/avatar` | `fan, manager, admin` | `POST` runs `media.py` (`kind='avatar'`, `512x512`); `DELETE` sets `avatarPath=NULL`; records `change_log` |
| `GET` | `/api/settings` | `public=True` | Returns `{siteName, logoPath}` from `app_settings` |
| `PUT` | `/api/admin/settings` | `admin` | Updates `siteName` (`max_len=60`); writes `audit_log` + `change_log` |
| `POST` | `/api/admin/settings/logo` | `admin` | Uploads branding logo (`kind='branding'`), updates `app_settings.logoPath` |

### 2.2 Manager & Invitation Endpoints
| Method | Route | `@access` Policy | Key Rules / Validations / Responses |
|---|---|---|---|
| `GET` | `/api/admin/managers` | `admin` | Lists all users with `role='manager'` |
| `POST` | `/api/admin/managers/invite` | `admin` | Auto-revokes expired open invites for team; blocks if active manager (`409`), open invite (`409`), or email exists (`409`); inserts SHA-256 token (`+3d`); returns `201 {token, inviteLink, teamName, email}` |
| `GET` | `/api/admin/invitations` | `admin` | Lists all invitations with creator `fullname` |
| `DELETE` | `/api/admin/invitations/<id>` | `admin` | Sets `revokedAt = datetime('now')` (`404` if missing) |
| `POST` | `/api/admin/managers/<id>/revoke` | `admin` | Sets `status='revoked'` and deletes all sessions for `manager_id` |
| `POST` | `/api/admin/managers/<id>/reinstate` | `admin` | Checks no other active manager occupies `teamName` (`409`); sets `status='active'` |
| `DELETE` | `/api/admin/managers/<id>` | `admin` | Nulls FKs (`invitations.usedBy`, `SquadSubmission.submittedBy`, `users.createdBy`), deletes sessions & user row |
| `GET` | `/api/invitations/<token>` | `public=True` | Checks token existence (`404`), `usedAt` (`410`), `revokedAt` (`410`), `expiresAt` (`410`); returns `{valid: true, teamName, email: masked}` |
| `POST` | `/api/register/manager` | `public=True` | Validates open non-expired token (`400`), atomically claims `usedAt` (`409` race guard), inserts `manager` bound to `inv.teamName`, creates session, returns `201 {token, user}` |

### 2.3 Teams, Players, Series, Squads & Realtime Endpoints
| Method | Route | `@access` Policy | Key Rules / Validations / Responses |
|---|---|---|---|
| `POST` | `/api/upload` | `admin` | Generic asset upload (`kind` in `{'team', 'flag', 'branding'}`) |
| `GET` | `/api/teams` / `/api/teams/<name>` | `fan, manager, admin` | Lists all teams or resolves detail (`404` if not found) |
| `POST` | `/api/teams` | `admin` | Creates team (`409` duplicate `teamName`); returns `201` |
| `PUT` | `/api/teams/<name>` | `admin` | Updates `country`, `headCoach`, `managerName`, `teamType`, `teamLogo`, `countryLogo` |
| `DELETE` | `/api/teams/<name>` | `admin` | Blocks (`409`) if referenced in `SeriesTeams`, `Squad`, `users`, or `invitations`; else deletes |
| `POST` | `/api/teams/<name>/flag` | `admin` | Saves flag (`kind='flag'`, `400x300`), updates `flagPath` & `countryLogo` |
| `GET` | `/api/players` / `/api/players/<pid>` | `fan, manager, admin` | Filters by `role`, `team`, `search`; normalizes `battingPosition`; computes `canEdit` |
| `POST` | `/api/players` | `admin, manager` | Manager forced to own `teamName` & country; Admin picks team or free agent; returns `201 {playerID}` |
| `PUT` | `/api/players/<pid>` | `admin, manager` | Manager stripped of `teamName`/`country`/`playerNationality`; `player_scope()` enforces own team (`403`) |
| `DELETE` | `/api/players/<pid>` | `admin, manager` | Blocked (`409`) if player is in any `SquadSubmission.status = 'final'`; else deletes within `player_scope()` |
| `POST` | `/api/players/<pid>/portrait` | `admin, manager` | Manager restricted to own team (`403`); saves `Players Pics/<Player Name>.<ext>` (`600x800`) |
| `PUT` | `/api/players/<pid>/assignment` | `admin` | Blocked (`409`) if locked in final squad; clears `SeriesSquadPlayers` & updates `teamName`, `playerNationality` |
| `GET` | `/api/series` / `/api/series/<id>` | `fan, manager, admin` | Orders favorite/own-team series first; computes `canSelectSquad`; `get_series_detail` enforces `can_view_squad` |
| `POST` / `PUT` / `DELETE` | `/api/series` / `/api/series/<id>` | `admin` | Requires `>= 2` distinct existing teams (`400`/`404`); creates `SeriesTeams` + `SquadSubmission ('pending')`; `DELETE` cascades |
| `GET` / `PUT` | `/api/series/<id>/squad/own` | `manager` | `GET` returns team roster + `selectedIDs` + `status` + `isLocked`; `PUT` saves draft (`0–30` own-team players, not locked `409`) |
| `POST` | `/api/series/<id>/squad/own/submit` | `manager` | UI validates `11–25` & `>=1 WicketKeeper` + `window.confirm()`; server validates `11–30` & own team & unlocked (`409`); sets `status='final'`, `finalizedAt=now` |
| `GET` | `/api/series/<id>/teams/<team>/squad` | `fan, manager, admin` | Privacy gate (`can_view_squad`): `draft`/`pending` hidden from Fans & rival Managers (`squad: []`) |
| `GET` | `/api/manager/squad-requests` | `manager` | Lists enrolled series and `SquadSubmission` statuses for manager's team |
| `POST` | `/api/events/ticket` | `fan, manager, admin` | Issues 30-second single-use SSE ticket in `EVENT_TICKETS` |
| `GET` | `/api/events` | `public=True` | SSE stream polling `change_log` every `1s`, filtered by `role`/`scopeTeam`/`scopeUserID` |
| `GET` | `/api/changes` | `fan, manager, admin` | Polling fallback (`?since=seq`) returning up to 50 visible `change_log` rows |
| `GET` | `/api/stats/overview` | `fan, manager, admin` | Returns live counts `{players, teams, squads, series}` |
| `GET` | `/api/squads` | `fan, manager, admin` | Reads legacy `Squad` table joined with `Team` |
| `POST` | `/api/contact` | `public=True` | Validates `name`, `email`, `message` (`<=1000`); inserts into `contact_messages` |
| `POST` | `/api/seed` / `/api/dev/reset` | `admin` | Gated dev utilities (`dev/reset` requires `APP_ENV=dev`, else `403`) |

### 2.4 Series Type Team Rules (`series.js` `SERIES_RULES`)
- `Bilateral`: `min: 2, max: 2`
- `Tri-Series`: `min: 3, max: 3`
- `Quad-Series`: `min: 4, max: 4`
- `Tournament`: `min: 3, max: null`
- `Knockout`, `League`, `ICC Event`: `min: 4, max: null`

---

## 3. Ready-to-Paste Draw.io Mermaid Diagrams (All 10 UML + ERD)

### 3.1 Use Case Diagram (Mermaid `flowchart LR`)
```mermaid
flowchart LR
    Guest["«actor»\nGuest"]
    Fan["«actor»\nFan"]
    Manager["«actor»\nManager"]
    Admin["«actor»\nAdmin"]

    Fan -->|inherits| Guest
    Manager -->|inherits| Fan
    Admin -->|inherits| Fan

    subgraph System["Cricket Team & Player Registry (CricketStats Pro)"]
        UC_Land(["View Landing Page"])
        UC_Contact(["Submit Contact Message"])
        UC_RegFan(["Register Fan Account"])
        UC_Login(["Log In"])
        UC_OnboardMgr(["Onboard Manager Account"])
        UC_ValInvite(["Validate Manager Invitation"])

        UC_Logout(["Log Out"])
        UC_Profile(["Manage Own Profile & Avatar"])
        UC_Pass(["Change Password"])
        UC_Dash(["View Dashboard Overview"])
        UC_Teams(["Browse Teams & Rosters"])
        UC_ExportRoster(["Export Roster CSV"])
        UC_Players(["Browse & Filter Players"])
        UC_PlayerCard(["View Player Card"])
        UC_Series(["Browse Series & Final Squads"])
        UC_PrefTeam(["Set Preferred Team"])
        UC_ExportSquad(["Export Squad CSV"])

        UC_MgrPlayers(["Manage Own Team Players"])
        UC_Portrait(["Upload Player Portrait"])
        UC_Squad(["Manage Series Squad"])
        UC_SaveDraft(["Save Squad Draft"])
        UC_SubmitSquad(["Submit & Lock Final Squad"])
        UC_ValSquad(["Validate Squad Rules"])
        UC_SquadReq(["View Own Squad Requests"])

        UC_AdminTeams(["Manage Teams"])
        UC_Flag(["Upload Team Flag"])
        UC_AdminPlayers(["Manage All Players"])
        UC_Reassign(["Reassign Player Team"])
        UC_AdminSeries(["Manage Series & Enrolled Teams"])
        UC_ViewDrafts(["View Any Draft & Final Squad"])
        UC_AdminMgrs(["Manage Managers & Invitations"])
        UC_InviteMgr(["Invite Manager"])
        UC_RevokeMgr(["Revoke / Reinstate / Delete Manager"])
        UC_RevokeInv(["Revoke Open Invitation"])
        UC_Branding(["Manage Platform Branding"])
    end

    Guest --- UC_Land
    Guest --- UC_Contact
    Guest --- UC_RegFan
    Guest --- UC_Login
    Guest --- UC_OnboardMgr
    UC_OnboardMgr -.->|"«include»"| UC_ValInvite

    Fan --- UC_Logout
    Fan --- UC_Profile
    Fan --- UC_Pass
    Fan --- UC_Dash
    Fan --- UC_Teams
    Fan --- UC_Players
    Fan --- UC_Series
    UC_ExportRoster -.->|"«extend»"| UC_Teams
    UC_PlayerCard -.->|"«extend»"| UC_Players
    UC_PrefTeam -.->|"«extend»"| UC_Series
    UC_ExportSquad -.->|"«extend»"| UC_Series

    Manager --- UC_MgrPlayers
    Manager --- UC_Squad
    Manager --- UC_SquadReq
    UC_Portrait -.->|"«extend»"| UC_MgrPlayers
    UC_SaveDraft -.->|"«extend»"| UC_Squad
    UC_SubmitSquad -.->|"«extend»"| UC_Squad
    UC_SubmitSquad -.->|"«include»"| UC_ValSquad

    Admin --- UC_AdminTeams
    Admin --- UC_AdminPlayers
    Admin --- UC_AdminSeries
    Admin --- UC_ViewDrafts
    Admin --- UC_AdminMgrs
    Admin --- UC_Branding
    UC_Flag -.->|"«extend»"| UC_AdminTeams
    UC_Reassign -.->|"«extend»"| UC_AdminPlayers
    UC_Portrait -.->|"«extend»"| UC_AdminPlayers
    UC_InviteMgr -.->|"«extend»"| UC_AdminMgrs
    UC_RevokeMgr -.->|"«extend»"| UC_AdminMgrs
    UC_RevokeInv -.->|"«extend»"| UC_AdminMgrs
```

---

### 3.2 Class Diagram (Mermaid `classDiagram`)
```mermaid
classDiagram
    class User {
        -id: int
        -fullname: string
        -email: string
        -passwordHash: string
        -role: string
        -status: string
        -avatarPath: string
        -preferredTeam: string
        -created: DateTime
        -lastLogin: DateTime
        +register(fullname: string, email: string, password: string) bool
        +login(email: string, password: string) Session
        +logout(token: string) void
        +updateProfile(fullname: string, email: string, preferredTeam: string) User
        +changePassword(currentPwd: string, newPwd: string) bool
        +uploadAvatar(file: ImageFile) string
    }

    class Fan {
        +browseTeams() List~Team~
        +browsePlayers(role: string, team: string, search: string) List~Player~
        +viewFinalSquad(seriesId: int, teamName: string) List~Player~
    }

    class Manager {
        +createOwnPlayer(data: PlayerDTO) Player
        +updateOwnPlayer(playerId: string, data: PlayerDTO) void
        +deleteOwnPlayer(playerId: string) void
        +getOwnSquad(seriesId: int) SquadView
        +saveSquadDraft(seriesId: int, playerIds: List~string~) SquadSubmission
        +submitFinalSquad(seriesId: int, playerIds: List~string~) SquadSubmission
    }

    class Admin {
        +createTeam(data: TeamDTO) Team
        +updateTeam(teamName: string, data: TeamDTO) void
        +deleteTeam(teamName: string) void
        +reassignPlayer(playerId: string, targetTeam: string) void
        +createSeries(name: string, type: string, teams: List~string~) Series
        +updateSeries(seriesId: int, data: SeriesDTO) void
        +deleteSeries(seriesId: int) void
        +inviteManager(teamName: string, email: string) Invitation
        +revokeManager(managerId: int) void
        +reinstateManager(managerId: int) void
        +updateBranding(siteName: string, logo: ImageFile) void
    }

    class Session {
        -tokenHash: string
        -created: DateTime
        -lastSeen: DateTime
        -expiresAt: DateTime
        -userAgent: string
        +isExpired() bool
        +refreshSlidingExpiry() void
        +revoke() void
    }

    class Invitation {
        -id: int
        -tokenHash: string
        -email: string
        -createdAt: DateTime
        -expiresAt: DateTime
        -usedAt: DateTime
        -revokedAt: DateTime
        +validate(rawToken: string) bool
        +consume(userId: int) void
        +revoke() void
    }

    class Team {
        -teamName: string
        -country: string
        -headCoach: string
        -managerName: string
        -teamType: string
        -teamLogo: string
        -countryLogo: string
        -flagPath: string
        +getRoster() List~Player~
        +uploadFlag(file: ImageFile) string
    }

    class Player {
        -playerID: string
        -playerName: string
        -playerDOB: Date
        -playerNationality: string
        -playerRole: string
        -battingStyle: string
        -bowlingStyle: string
        -battingOrder: string
        -battingPosition: string
        -playerPic: string
        -portraitPath: string
        +uploadPortrait(file: ImageFile) string
        +isLockedInFinalSquad() bool
    }

    class Series {
        -seriesID: int
        -seriesName: string
        -seriesType: string
        -teamsCount: int
        +enrollTeam(team: Team) void
        +getSubmissions() List~SquadSubmission~
    }

    class SquadSubmission {
        -status: string
        -updated: DateTime
        -finalizedAt: DateTime
        +saveDraft(players: List~Player~) void
        +finalize(players: List~Player~) void
    }

    class SeriesSquadPlayer {
        -id: int
        -isCaptain: bool
        -isViceCaptain: bool
    }

    class AppSetting {
        -key: string
        -value: string
        -updated: DateTime
    }

    class ContactMessage {
        -id: int
        -name: string
        -email: string
        -message: string
        -created: DateTime
    }

    class AuditLog {
        -id: int
        -action: string
        -target: string
        -detail: string
        -ip: string
        -created: DateTime
    }

    class ChangeLog {
        -seq: int
        -entity: string
        -entityKey: string
        -action: string
        -scopeTeam: string
        -scopeUserID: int
        -created: DateTime
    }

    User <|-- Fan
    User <|-- Manager
    User <|-- Admin

    User "1" *-- "0..*" Session : owns
    Admin "1" --> "0..*" Invitation : creates
    Team "1" -- "0..1" Manager : managed by
    Team "1" -- "0..*" Invitation : receives
    Team "1" o-- "0..*" Player : roster
    Series "1" *-- "2..*" SquadSubmission : tracks
    Team "1" -- "0..*" SquadSubmission : submits
    Manager "0..1" -- "0..*" SquadSubmission : submits
    SquadSubmission "1" *-- "0..30" SeriesSquadPlayer : contains
    Player "1" -- "0..*" SeriesSquadPlayer : included in
    Admin "1" --> "0..*" AppSetting : updates
    User "0..1" --> "0..*" AuditLog : logs
```

---

### 3.3 Object Diagram (Mermaid `classDiagram` Snapshot with Real DB Data)
```mermaid
classDiagram
    class admin1_Admin {
        <<object>>
        id = 1
        fullname = "System Admin Updated"
        email = "admin@cricket.com"
        role = "admin"
        status = "active"
    }
    class mgrPK_Manager {
        <<object>>
        id = 2
        fullname = "Pakistan Manager"
        email = "manager@pakistan.com"
        role = "manager"
        status = "active"
    }
    class fan1_Fan {
        <<object>>
        id = 3
        fullname = "Saim Farooq"
        email = "sflegend43@gmail.com"
        role = "fan"
        status = "active"
    }
    class teamPK_Team {
        <<object>>
        teamName = "Pakistan Cricket Team"
        country = "Pakistan"
        headCoach = "Mike Hesson"
        teamType = "National"
    }
    class teamIN_Team {
        <<object>>
        teamName = "Indian Cricket Team"
        country = "India"
        headCoach = "Gautam Gambhir"
        teamType = "National"
    }
    class player1_Player {
        <<object>>
        playerID = "P0004342B"
        playerName = "Shaheen Afridi"
        playerDOB = "2000-04-06"
        playerRole = "Bowler"
        battingStyle = "Left-Hand"
        bowlingStyle = "Left-arm Fast"
        battingPosition = "TAIL"
    }
    class player2_Player {
        <<object>>
        playerID = "P75AF86F9"
        playerName = "Mohammad Rizwan"
        playerDOB = "1992-06-01"
        playerRole = "WicketKeeper"
        battingStyle = "Right-Hand"
        battingPosition = "TOP_ORDER"
    }
    class series67_Series {
        <<object>>
        seriesID = 67
        seriesName = "Asia Champions Trophy 2026"
        seriesType = "Bilateral"
        teamsCount = 2
    }
    class subPK_SquadSubmission {
        <<object>>
        status = "final"
        finalizedAt = "2026-10-25 19:46:26"
    }
    class subIN_SquadSubmission {
        <<object>>
        status = "pending"
        finalizedAt = null
    }

    mgrPK_Manager -- teamPK_Team : manages
    teamPK_Team -- player1_Player : roster
    teamPK_Team -- player2_Player : roster
    series67_Series -- subPK_SquadSubmission : tracks
    series67_Series -- subIN_SquadSubmission : tracks
    teamPK_Team -- subPK_SquadSubmission : submits
    teamIN_Team -- subIN_SquadSubmission : submits
    subPK_SquadSubmission -- player1_Player : includes
    subPK_SquadSubmission -- player2_Player : includes
```

---

### 3.4 Component Diagram (Mermaid `flowchart LR`)
```mermaid
flowchart LR
    subgraph ClientTier["Client Browser Components"]
        UI["«component»\nFrontendWebUI\n(11 HTML + 8 JS Modules)"]
        IAuth_req(("IAuthAPI"))
        IReg_req(("IRegistryAPI"))
        ISquad_req(("ISquadAPI"))
        IAdmin_req(("IAdminAPI"))
        ISSE_req(("IRealtimeEvents"))
        UI --- IAuth_req
        UI --- IReg_req
        UI --- ISquad_req
        UI --- IAdmin_req
        UI --- ISSE_req
    end

    subgraph ServerTier["Flask Application Server Components"]
        API["«component»\nFlaskAPIGateway\n(app.py)"]
        RBAC["«component»\nRBACSecurityMiddleware\n(rbac.py)"]
        SquadEng["«component»\nSquadWorkflowEngine\n(app.py)"]
        Media["«component»\nMediaProcessingPipeline\n(media.py / Pillow)"]
        Sync["«component»\nRealtimeOutboxService\n(app.py SSE & Polling)"]
        Mig["«component»\nMigrationsEngine\n(migrations.py v1-v15)"]

        IRBAC(("IRBACSecurity"))
        IMedia(("IMediaPipeline"))
        ISquadProv(("ISquadWorkflow"))
        IDB(("IDatabaseAccess"))
        IFS(("IFileStorage"))

        RBAC --- IRBAC
        Media --- IMedia
        SquadEng --- ISquadProv
    end

    subgraph DataTier["Persistence & Storage Components"]
        DB["«component»\nSQLiteDatabase\n(cricket_stats.db WAL)"]
        FS["«component»\nLocalMediaStorage\n(images/uploads, Players Pics)"]
        DB --- IDB
        FS --- IFS
    end

    IAuth_req -->|"HTTP / JSON"| API
    IReg_req -->|"HTTP / JSON"| API
    ISquad_req -->|"HTTP / JSON"| API
    IAdmin_req -->|"HTTP / JSON"| API
    ISSE_req -->|"SSE / Polling"| Sync

    API -->|"uses"| IRBAC
    API -->|"uses"| IMedia
    API -->|"uses"| ISquadProv
    API -->|"queries"| IDB
    RBAC -->|"sessions/audit"| IDB
    SquadEng -->|"atomic txns"| IDB
    Sync -->|"reads change_log"| IDB
    Mig -->|"startup DDL"| IDB
    Media -->|"writes PNG/JPG"| IFS
```

---

### 3.5 Deployment Diagram (Mermaid `flowchart TB`)
```mermaid
flowchart TB
    subgraph ClientNode["«device» Client Workstation / Mobile"]
        subgraph BrowserEE["«executionEnvironment» Web Browser (Chrome / Edge)"]
            WebPages["«artifact»\nHTML5 / CSS3 / Vanilla JS\n(11 Pages + 8 JS Files)"]
            LocalStore["«artifact»\nlocalStorage\n(cricketToken, cricketUser,\ncricketRememberEmail)"]
        end
    end

    subgraph ServerNode["«device» Application Server (127.0.0.1:5001)"]
        subgraph FlaskEE["«executionEnvironment» Python 3.14.2 + Flask 3.1.2 / Werkzeug 3.1.4"]
            AppPy["«artifact» app.py"]
            RbacPy["«artifact» rbac.py"]
            MigPy["«artifact» migrations.py"]
            MediaPy["«artifact» media.py (Pillow 13.0)"]
        end
        subgraph DiskEE["«executionEnvironment» Local File System & SQLite 3.50.4 (WAL)"]
            SQLiteDB["«artifact» cricket_stats.db\n(15 Tables, 2 Triggers)"]
            UploadsDir["«artifact» images/uploads/*\n& Players Pics/*"]
        end
    end

    subgraph CDNNode["«device» External CDN Hosts"]
        GFonts["«artifact» Google Fonts\n(Inter, Archivo, Cabinet Grotesk)"]
        FlagCDN["«artifact» FlagCDN\n(Fallback Country Flags)"]
    end

    ClientNode <-->|"«HTTP / JSON / SSE (:5001)»"| ServerNode
    ClientNode -->|"«HTTPS»"| CDNNode
    FlaskEE <-->|"«SQLite3 WAL & Disk I/O»"| DiskEE
```

---

### 3.6 Sequence Diagrams (Core Flows — Mermaid `sequenceDiagram`)

#### 3.6.1 Login & Session Creation
```mermaid
sequenceDiagram
    actor User
    participant UI as login.js
    participant RBAC as rbac.py
    participant API as app.py (/api/login)
    participant DB as SQLiteDB

    User->>UI: Enter email & password, click Login
    activate UI
    UI->>UI: Validate email & non-empty password
    alt [Invalid client format]
        UI-->>User: Show inline field error
    else [Valid format]
        UI->>API: POST /api/login {email, password}
        activate API
        API->>RBAC: is_throttled("login_ip_email", 6, 60)
        activate RBAC
        alt [Throttled]
            RBAC-->>API: True
            API-->>UI: 429 Too many failed login attempts
            UI-->>User: Show rate-limit error
        else [Allowed]
            RBAC-->>API: False
            deactivate RBAC
            API->>DB: SELECT * FROM users WHERE email=? COLLATE NOCASE
            activate DB
            DB-->>API: user row or null
            deactivate DB
            alt [Missing user OR invalid password hash]
                API-->>UI: 401 Invalid credentials
                UI-->>User: Show "Incorrect email or password."
            else [user.status != 'active']
                API-->>UI: 401 Account has been revoked
                UI-->>User: Show revoked message
            else [Authenticated & active]
                API->>RBAC: reset_throttle() & create_session(userID)
                activate RBAC
                RBAC->>DB: INSERT INTO sessions (tokenHash, userID, expiresAt +7d)
                activate DB
                DB-->>RBAC: OK
                deactivate DB
                RBAC-->>API: raw_token
                deactivate RBAC
                API->>DB: UPDATE users.lastLogin & INSERT audit_log ('LOGIN_SUCCESS')
                activate DB
                DB-->>API: COMMIT
                deactivate DB
                API-->>UI: 200 OK {token, user}
                UI->>UI: Save cricketUser & cricketToken in localStorage
                UI-->>User: Redirect to index.html
            end
        end
        deactivate API
    end
    deactivate UI
```

#### 3.6.2 Admin Invite Manager & Manager Onboarding
```mermaid
sequenceDiagram
    actor Admin
    participant AdmUI as admin.html
    participant API as app.py
    participant DB as SQLiteDB
    actor Mgr as InvitedManager
    participant RegUI as register-manager.html

    Admin->>AdmUI: Select team + email, submit invite
    activate AdmUI
    AdmUI->>API: POST /api/admin/managers/invite (Bearer Admin)
    activate API
    API->>DB: Auto-revoke expired open invites for team
    activate DB
    API->>DB: Check active manager, open invite, duplicate email
    alt [Conflict exists]
        DB-->>API: Conflict found
        API-->>AdmUI: 409 Conflict
        AdmUI-->>Admin: Show error alert
    else [Team & email available]
        DB-->>API: Clear
        API->>DB: INSERT invitations (tokenHash, expiresAt=+3d) + audit_log + change_log
        DB-->>API: COMMIT
        API-->>AdmUI: 201 Created {token, inviteLink}
        AdmUI-->>Admin: Display copyable invite link
    end
    deactivate DB
    deactivate API
    deactivate AdmUI

    Mgr->>RegUI: Open /register-manager.html?token=...
    activate RegUI
    RegUI->>API: GET /api/invitations/{token}
    activate API
    API->>DB: SELECT * FROM invitations WHERE tokenHash=sha256(token)
    activate DB
    DB-->>API: invitation row or null
    deactivate DB
    alt [Missing / used / revoked / expired]
        API-->>RegUI: 404 or 410 {valid: false, error}
        RegUI-->>Mgr: Show error card
    else [Valid invitation]
        API-->>RegUI: 200 {valid: true, teamName, maskedEmail}
        RegUI-->>Mgr: Render form with read-only team & email
        Mgr->>RegUI: Enter fullname + password, submit
        RegUI->>API: POST /api/register/manager {token, fullname, password}
        API->>DB: Atomic UPDATE invitations SET usedAt=now WHERE usedAt IS NULL
        activate DB
        alt [Already claimed concurrently]
            DB-->>API: rowcount=0
            API-->>RegUI: 409 Invitation already used
        else [Claimed]
            API->>DB: INSERT users (role='manager', teamName) & create_session()
            DB-->>API: COMMIT
            API-->>RegUI: 201 Created {token, user}
            RegUI->>RegUI: Save token & user in localStorage
            RegUI-->>Mgr: Redirect to index.html
        end
        deactivate DB
    end
    deactivate API
    deactivate RegUI
```

#### 3.6.3 Series Squad Selection, Draft Save & Final Submission
```mermaid
sequenceDiagram
    actor Manager
    participant UI as series.js
    participant API as app.py (save_squad)
    participant DB as SQLiteDB (Triggers)

    Manager->>UI: Click "Select / Edit Squad"
    activate UI
    UI->>API: GET /api/series/{id}/squad/own (Bearer Manager)
    activate API
    API->>DB: Verify SeriesTeams enrollment & fetch roster + selectedIDs + status
    activate DB
    DB-->>API: {roster, selectedIDs, status, isLocked}
    deactivate DB
    API-->>UI: 200 OK
    deactivate API
    UI-->>Manager: Render #squadSelectModal

    alt [Save Draft clicked]
        Manager->>UI: Select 0..25 players, click "Save Draft"
        UI->>API: PUT /api/series/{id}/squad/own {playerIDs}
        activate API
        API->>DB: Validate <=30, team ownership, status!='final' + Triggers
        activate DB
        alt [Already final]
            DB-->>API: status=='final'
            API-->>UI: 409 Squad already finalized and locked
        else [Valid draft]
            API->>DB: Replace SeriesSquadPlayers & upsert SquadSubmission('draft')
            API->>DB: record_change('squads', scope_team=team)
            DB-->>API: COMMIT
            API-->>UI: 200 {success: true, status: 'draft'}
        end
        deactivate DB
        deactivate API
    else [Submit & Lock clicked]
        Manager->>UI: Click "Submit & Lock Squad"
        UI->>UI: Check selectedIds >= 11 AND >= 1 WicketKeeper
        alt [Client validation fails]
            UI-->>Manager: Show error toast
        else [Client validation passes]
            UI-->>Manager: window.confirm("Once finalized, cannot be edited")
            Manager->>UI: Confirm submission
            UI->>API: POST /api/series/{id}/squad/own/submit {playerIDs}
            activate API
            API->>DB: Validate >=11, <=30, team ownership, unlocked + Triggers
            activate DB
            alt [Rule violation or locked]
                DB-->>API: Error
                API-->>UI: 400 or 409 Error
            else [Valid finalization]
                API->>DB: Replace SeriesSquadPlayers & upsert SquadSubmission('final', finalizedAt=now)
                API->>DB: record_change('squads', scope_team=None)
                DB-->>API: COMMIT
                API-->>UI: 200 {success: true, status: 'final'}
                UI-->>Manager: Show locked confirmation view
            end
            deactivate DB
            deactivate API
        end
    end
    deactivate UI
```

---

### 3.7 Communication (Collaboration) Diagrams (Mermaid `flowchart LR`)
> Mirrors Sequence Diagrams without `initialize` or `end` boxes, using Dewey decimal numbering.

```mermaid
flowchart LR
    U[":Manager"]
    UI[":series.js"]
    RBAC[":rbac.py"]
    API[":app.py"]
    DB[":SQLiteDB"]

    U -->|"1: openSquadSelector()\n2: click Submit & Confirm"| UI
    UI -->|"1.1: GET /api/series/{id}/squad/own\n2.1: POST /api/series/{id}/squad/own/submit"| RBAC
    RBAC -->|"1.2: resolve_session() & @access('manager')\n2.2: resolve_session() & @access('manager')"| API
    API -->|"1.3: SELECT roster, selectedIDs, status\n2.3: BEGIN IMMEDIATE + save_squad(final=True)"| DB
    DB -->|"1.4: return squad state\n2.4: triggers pass & COMMIT ('final')"| API
    API -->|"1.5: 200 OK {roster, status}\n2.5: 200 OK {status: 'final'}"| UI
    UI -->|"1.6: render checklist\n2.6: show locked confirmation"| U
```

---

### 3.8 Activity Diagram with Swimlanes (Mermaid `flowchart TD`)
> Shows Squad Selection & Finalization across 4 Swimlanes with empty decision diamonds `{ }`.

```mermaid
flowchart TD
    subgraph S1["Manager"]
        Start(( )) --> OpenModal["Open #squadSelectModal"]
        SelectPlayers["Toggle players (max 25)"]
        ChooseAction{" "}
        ConfirmDialog{" "}
        Done(( ))
    end

    subgraph S2["Browser UI (series.js)"]
        FetchOwn["GET /api/series/{id}/squad/own"]
        CheckLockedUI{" "}
        ShowLocked["Display read-only locked state"]
        CheckClientRules{" "}
        ToastErr["Show validation toast\n(min 11 or need >=1 WK)"]
        ShowConfirm["Prompt window.confirm()"]
        SendDraft["PUT /api/series/{id}/squad/own"]
        SendFinal["POST /api/series/{id}/squad/own/submit"]
        ShowDone["Render locked confirmation"]
    end

    subgraph S3["Flask API (app.py & rbac.py)"]
        VerifyAuth["Verify Bearer token & 'manager' role"]
        ValidateServer["Validate team enrollment,\nownership, <=30, min 11 if final"]
        ReturnErr["Return 400 / 403 / 409 error"]
    end

    subgraph S4["SQLite DB (Triggers)"]
        CheckNotFinal{" "}
        TriggersRun["Run trg_squad_player_in_team\n& trg_squad_not_locked"]
        CommitDB["Update SeriesSquadPlayers,\nSquadSubmission & change_log"]
    end

    OpenModal --> FetchOwn
    FetchOwn --> VerifyAuth
    VerifyAuth --> CheckLockedUI
    CheckLockedUI -->|"[isLocked == true]"| ShowLocked --> Done
    CheckLockedUI -->|"[isLocked == false]"| SelectPlayers
    SelectPlayers --> ChooseAction
    ChooseAction -->|"[Save Draft]"| SendDraft --> ValidateServer
    ChooseAction -->|"[Submit Final]"| CheckClientRules
    CheckClientRules -->|"[count < 11 OR no WK]"| ToastErr --> SelectPlayers
    CheckClientRules -->|"[count >= 11 AND >= 1 WK]"| ShowConfirm --> ConfirmDialog
    ConfirmDialog -->|"[Cancel]"| SelectPlayers
    ConfirmDialog -->|"[Confirm]"| SendFinal --> ValidateServer

    ValidateServer --> CheckNotFinal
    CheckNotFinal -->|"[Invalid or already final]"| ReturnErr --> ToastErr
    CheckNotFinal -->|"[Valid]"| TriggersRun --> CommitDB --> ShowDone --> Done
```

---

### 3.9 State Machine Diagrams (True Entity Lifecycles — Mermaid `stateDiagram-v2`)

#### 3.9.1 `SquadSubmission` Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Pending : createSeries() or addTeamToSeries() / status = 'pending'
    Pending --> Draft : saveDraft(playerIDs) [0 <= count <= 30 AND ownedByTeam] / upsert SeriesSquadPlayers
    Pending --> Final : submitFinal(playerIDs) [11 <= count <= 30 AND ownedByTeam] / finalizedAt = now
    Draft --> Draft : saveDraft(playerIDs) [0 <= count <= 30 AND ownedByTeam] / replace SeriesSquadPlayers
    Draft --> Final : submitFinal(playerIDs) [11 <= count <= 30 AND ownedByTeam] / finalizedAt = now
    Final --> Final : saveDraft() or submitFinal() [blocked -> 409 / trg_squad_not_locked]
    Final --> [*] : deleteSeries() or deleteTeam() / ON DELETE CASCADE
```

#### 3.9.2 `Invitation` Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Open : inviteManager(team, email) [no active mgr & no open invite] / expiresAt = now + 3d
    Open --> Used : registerManager(token) [now <= expiresAt] / atomic usedAt = now, usedBy = userID
    Open --> Revoked : revokeInvitation(id) / revokedAt = now
    Open --> Expired : timeElapsed [now > expiresAt]
    Expired --> Revoked : inviteManager(team, email) / auto-revoke stale invite
    Used --> [*]
    Revoked --> [*]
```

#### 3.9.3 `ManagerAccount` & `Session` Lifecycles
```mermaid
stateDiagram-v2
    state "Manager Account" as Mgr {
        [*] --> Active : registerManager() / status='active'
        Active --> Revoked : revokeManager() / status='revoked', delete sessions
        Revoked --> Active : reinstateManager() [team slot free] / status='active'
        Active --> Deleted : deleteManager() / null FKs, delete user
        Revoked --> Deleted : deleteManager() / null FKs, delete user
        Deleted --> [*]
    }
```

```mermaid
stateDiagram-v2
    state "User Session" as Sess {
        [*] --> Active : login() or registerManager() / expiresAt = now + 7d
        Active --> Active : resolve_session() [lastSeen < now - 1h] / extend expiresAt +7d
        Active --> Revoked : logout() OR changePassword() OR revokeManager() / DELETE session
        Active --> Expired : resolve_session() [now > expiresAt] / DELETE session
        Revoked --> [*]
        Expired --> [*]
    }
```

---

### 3.10 Package Diagram (Mermaid `flowchart TB`)
```mermaid
flowchart TB
    subgraph PresentationLayer["«package» PresentationLayer"]
        PublicViews["«package» PublicViews\n(landing, login, signup, register-manager)"]
        AppViews["«package» AppViews\n(index, players, teams, roster, series, admin, profile)"]
        SharedUI["«package» SharedNavigation\n(navbar.js, shell.js, CSS stylesheets)"]
    end

    subgraph ApplicationLayer["«package» ApplicationLayer"]
        APIRoutes["«package» APIRoutes\n(app.py)"]
        RBACSec["«package» RBACAndSecurity\n(rbac.py)"]
        MediaPipe["«package» MediaPipeline\n(media.py)"]
    end

    subgraph DataLayer["«package» DataLayer"]
        Migrations["«package» SchemaMigrations\n(migrations.py)"]
        SQLiteDB["«package» SQLitePersistence\n(cricket_stats.db)"]
        FileStore["«package» MediaFileStore\n(images/uploads, Players Pics)"]
    end

    subgraph VerificationLayer["«package» VerificationLayer"]
        RBACTests["«package» RBACConstraintTests\n(tests/test_rbac_constraints.py)"]
    end

    PublicViews -.->|"«import»"| SharedUI
    AppViews -.->|"«import»"| SharedUI
    PresentationLayer -.->|"«HTTP / JSON / SSE»"| APIRoutes
    APIRoutes -.->|"«import»"| RBACSec
    APIRoutes -.->|"«import»"| MediaPipe
    APIRoutes -.->|"«import»"| Migrations
    RBACSec -.->|"«import»"| SQLiteDB
    Migrations -.->|"«import»"| SQLiteDB
    MediaPipe -.->|"«import»"| FileStore
    RBACTests -.->|"«import»"| APIRoutes
    RBACTests -.->|"«import»"| RBACSec
```

---

### 3.11 Entity-Relationship Diagram (Mermaid `erDiagram`)
```mermaid
erDiagram
    Team ||--o{ Players : "has_roster (SET NULL)"
    Team ||--o{ users : "assigned_manager"
    Team ||--o{ invitations : "receives_invites"
    Team ||--o{ SeriesTeams : "enrolled_in (CASCADE)"
    Series ||--|{ SeriesTeams : "includes (CASCADE)"
    Series ||--|{ SquadSubmission : "tracks (CASCADE)"
    Team ||--o{ SquadSubmission : "submits (CASCADE)"
    SquadSubmission ||--o{ SeriesSquadPlayers : "contains (0..30)"
    Players ||--o{ SeriesSquadPlayers : "selected_in (CASCADE)"
    users ||--o{ sessions : "authenticates (CASCADE)"
    users ||--o{ invitations : "createdBy_or_usedBy"
    users ||--o{ SquadSubmission : "submittedBy"
    users ||--o{ app_settings : "updatedBy"
    users ||--o{ users : "createdBy"
    Team ||--o| Squad : "legacy_squad (CASCADE)"

    Team {
        TEXT teamName PK
        TEXT country
        TEXT headCoach
        TEXT managerName
        TEXT teamType
        TEXT teamLogo
        TEXT countryLogo
        TEXT flagPath
    }
    Players {
        TEXT playerID PK
        TEXT playerName
        TEXT playerDOB
        TEXT playerNationality
        TEXT playerRole
        TEXT teamName FK
        TEXT playerPic
        TEXT battingStyle
        TEXT bowlingStyle
        TEXT battingOrder
        TEXT battingPosition
        TEXT portraitPath
    }
    users {
        INTEGER id PK
        TEXT fullname
        TEXT email UK
        TEXT password
        TEXT role
        TEXT teamName FK
        TEXT status
        TEXT avatarPath
        TEXT created
        TEXT lastLogin
        INTEGER createdBy FK
        TEXT preferredTeam
    }
    sessions {
        TEXT tokenHash PK
        INTEGER userID FK
        TEXT created
        TEXT lastSeen
        TEXT expiresAt
        TEXT userAgent
    }
    invitations {
        INTEGER id PK
        TEXT tokenHash UK
        TEXT teamName FK
        TEXT email
        INTEGER createdBy FK
        TEXT createdAt
        TEXT expiresAt
        TEXT usedAt
        INTEGER usedBy FK
        TEXT revokedAt
    }
    Series {
        INTEGER seriesID PK
        TEXT seriesName
        TEXT seriesType
        INTEGER teamsCount
    }
    SeriesTeams {
        INTEGER id PK
        INTEGER seriesID FK
        TEXT teamName FK
    }
    SquadSubmission {
        INTEGER seriesID PK,FK
        TEXT teamName PK,FK
        TEXT status
        INTEGER submittedBy FK
        TEXT updated
        TEXT finalizedAt
    }
    SeriesSquadPlayers {
        INTEGER id PK
        INTEGER seriesID FK
        TEXT teamName FK
        TEXT playerID FK
        INTEGER isCaptain
        INTEGER isViceCaptain
    }
```

---

## 4. Prompt Template for Claude (If You Need Additional Sub-Diagrams)

> Using `uml_mermaid_blueprint.md`, generate standard UML 2.5 **Mermaid** code compatible with Draw.io (`Arrange -> Insert -> Advanced -> Mermaid`) for **[specify diagram, e.g., Sequence Diagram for Player CRUD / Activity Diagram for Manager Onboarding / State Diagram for Player Assignment]**.
> Follow Section 0 rules strictly, use only verified routes/tables/fields from Sections 1–2, and output clean Mermaid code blocks ready to paste into Draw.io.
