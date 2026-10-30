# PART 0: Control, Reader Guide and Errata

## 0.1 Document Control & Evidence Snapshot

- **Project Title:** Cricket Team & Player Registry System
- **UI Brand Name / Public Header:** CricketStats Pro (`app_settings.siteName`)
- **Snapshot Date:** 26 October 2026
- **Auditor Role:** Senior Software Architect, Security Reviewer, Database Analyst, UX Systems Analyst, QA Lead
- **Environment & Tools Verified at Runtime:**
  - Python: `3.14.2` (tags/v3.14.2:df79316, 64-bit AMD64) [VERIFIED: `CMD: python -V`]
  - Flask: `3.1.2` (`requirements.txt: flask>=3.0,<4.0`) [VERIFIED: `importlib.metadata.version('flask')`]
  - Werkzeug: `3.1.4` (`requirements.txt: werkzeug>=3.0,<4.0`) [VERIFIED: `importlib.metadata.version('werkzeug')`]
  - SQLite: `3.50.4` runtime engine [VERIFIED: `sqlite3.sqlite_version`]
  - Pillow: `13.0.0` (`requirements.txt: pillow>=10.0`) [VERIFIED: `importlib.metadata.version('pillow')`]
  - pytest: `9.1.1` (`requirements.txt: pytest>=8.0`) [VERIFIED: `importlib.metadata.version('pytest')`]
  - Node.js: `v24.18.0` [VERIFIED: `node -v`]
  - Operating System: Windows 10/11 (PowerShell 5.1 runtime)

### Active Codebase Inventory Snapshot

| File Path | Lines | SHA-256 (12 hex) | Classification | Primary Responsibility | Loaded / Called By |
|---|---|---|---|---|---|
| `app.py` | 1,532 | `49635f7560a6` | ACTIVE | Flask web server, 70 routes (18 page/static + 52 JSON API), SQLite transaction wrapper, audit/change log dispatch | `Start_App.bat`, WSGI server |
| `rbac.py` | 308 | `13a2ebf914b1` | ACTIVE | Token validation, PBKDF2 hashing, session sliding expiry, `@access` decorator, SQL scoping helpers, rate limiting | `app.py`, `tests/test_rbac_constraints.py` |
| `migrations.py` | 390 | `5428fb12d763` | ACTIVE | Idempotent schema migration runner (v1 to v14), DDL triggers, schema version table | `app.py:main`, CLI |
| `media.py` | 90 | `7303f2ff11a9` | ACTIVE | Image upload pipeline (Pillow validation, 3 MB limit, EXIF stripping, resizing, UUID naming) | `app.py` upload routes |
| `requirements.txt` | 4 | `eb78370129a3` | ACTIVE | Python runtime dependencies specification | pip installer |
| `Start_App.bat` | 21 | `d2df79e2a4be` | ACTIVE | Windows shell runner: launches `index.html` in browser and loops Flask execution on crash/exit | Developer / User |
| `cricket_stats.db` | 15 tables | SQLite WAL | ACTIVE | Live application database (15 tables, 2 triggers, 5 named indexes) | `app.py`, `migrations.py` |
| `app.css` | 24,389 | `84fe45c36195` | ACTIVE | Core stylesheet: CSS variables, design tokens, responsive typography, modal dialogs, role badges | All 11 HTML pages |
| `navbar.css` | 385 | `20d297ffda7b` | ACTIVE | Capsule navbar styling, brand lockup, mobile drawer layout | All 11 HTML pages |
| `navbar.js` | 363 | `617b019318b7` | ACTIVE | Dynamic header injection, role-based navlinks, mobile hamburger drawer, brand loader | All 11 HTML pages |
| `shell.js` | 44 | `8f070183ee42` | ACTIVE | Authenticated page session guard (`!getUser() -> landing.html`), toast emitter (`CricketShell.toast`) | `index`, `teams`, `roster`, `players`, `series` |
| `auth.js` | 114 | `79c8d55fa61e` | ACTIVE | Login handler, localStorage sync (`cricketToken`, `cricketUser`), redirect to `index.html` | `login.html` |
| `signup.js` | 121 | `f796120536ef` | ACTIVE | Fan registration form handling, client field validation, redirect to `login.html` | `signup.html` |
| `teams.js` | 498 | `4840505d97ec` | ACTIVE | Teams directory client: search filter, team cards, CRUD modals (`addTeamModal`, `editTeamModal`, `deleteTeamModal`) | `teams.html` |
| `roster.js` | 563 | `303ad8f09d84` | ACTIVE | Team roster view: role filter pills, player modal, quick stats, manager add player modal | `roster.html` |
| `players.js` | 618 | `5078518be46b` | ACTIVE | Global player registry: role filter, search, country dropdown, CRUD modals (`addModal`, `editModal`, `deleteModal`) | `players.html` |
| `series.js` | 6,612 | `16867e3fa4f4` | ACTIVE | Tournament & bilateral series client: series CRUD, squad picking modal, squad view modal with composition mix | `series.html` |
| `index.html` | 511 | `15e478553258` | ACTIVE | Authenticated dashboard: quick overview stats, action cards, quick-view series & squads modals | Browser root |
| `landing.html` | 231 | `a793a525a743` | ACTIVE | Unauthenticated public showcase: marketing hero, feature cards, contact modal | Browser guest landing |
| `login.html` | 118 | `602b9dc3f140` | ACTIVE | Authentication page: email/password credentials, show/hide password, error banner | Guest login |
| `signup.html` | 140 | `c874b21696aa` | ACTIVE | Public fan registration: fullname, email, password, confirm password | Guest registration |
| `register-manager.html` | 134 | `7c2513f5082d` | ACTIVE | Tokenized manager registration: invitation token validation, password setup, team binding | Invited manager onboarding |
| `teams.html` | 240 | `9db0938479e0` | ACTIVE | Teams directory view with admin Add Team action and responsive grid | Authenticated users |
| `roster.html` | 246 | `cf797be982e0` | ACTIVE | Single team player roster with role breakdown and player detail card | Authenticated users |
| `players.html` | 243 | `3f7bc22d645e` | ACTIVE | Universal player catalogue with search, role filters, country filter, edit/delete controls | Authenticated users |
| `series.html` | 277 | `2b8a07c4c3e8` | ACTIVE | Tournament & bilateral series view, manager squad selection dialog, squad composition viewer | Authenticated users |
| `admin.html` | 913 | `2b7b5dc66099` | ACTIVE | System administration console: Manager Invitations tab, Active Managers tab, Site Branding tab | Admin only |
| `profile.html` | 224 | `11d33bb2155e` | ACTIVE | User profile editor: fullname/email edit, avatar upload/remove, password change form | Authenticated users |

---

## 0.2 Instructions to Downstream Chatbots

> [!IMPORTANT]
> **MANDATORY READING RULES FOR DOWNSTREAM AI SYSTEMS (Claude, ChatGPT, Gemini, etc.):**
> 1. **Treat `[VERIFIED]` as absolute ground truth.** Every factual claim marked `[VERIFIED]` has been extracted directly from running source code, SQLite schema inspection, or automated test output in the actual workspace.
> 2. **Never claim `[PLANNED]`, `[PROPOSED]`, `[MISSING]`, `[REMOVED]` or `[STALE-DOC]` items as working features.** A report claiming features that do not exist in the live code will cause the students to fail the technical examination.
> 3. **Never invent names, student IDs, registration numbers, submission dates, or academic citations.** Use the provided placeholders `[STUDENT TO FILL]` and `[VERIFY EXISTENCE AND RELEVANCE]`.
> 4. **If a detail is not present in this document, state explicitly that it is not available.** Do not extrapolate or guess plausible behaviors.
> 5. **Observe the three distinct enforcement layers:** Browser JavaScript client checks, Flask Python backend checks, and SQLite database schema triggers/constraints. A rule present in the UI is not necessarily checked by the server or database.

---

## 0.3 Evidence Label Legend

| Label | Definition | Usage in this Specification |
|---|---|---|
| `[VERIFIED]` | Directly confirmed by code inspection, database DDL/query, command execution, or automated test output. | Used for all confirmed features, parameters, constraints, and data counts. Evidence cited in parenthesis. |
| `[PARTIAL]` | Partially implemented; one layer implements it while another layer lacks or contradicts it. | Used where frontend and backend validation rules diverge (e.g. squad wicketkeeper check). |
| `[INFERRED]` | Logical technical deduction based on evidence, not explicitly written in documentation. | Used to explain software engineering rationale ("Why") behind architectural patterns. |
| `[PLANNED]` | Documented in previous task plans or roadmaps but absent from running code. | Identifies intended roadmap milestones that remain unwritten. |
| `[MISSING]` | Expected in a conventional system or claimed in older documentation, but confirmed absent. | Identifies absent subsystems (e.g. CSRF tokens, email dispatch, password reset). |
| `[REMOVED]` | Existed in previous database migrations or earlier git revisions and was intentionally dropped. | Identifies dropped features (e.g. series status lifecycle in v13, notifications table in v14). |
| `[STALE-DOC]` | Found in older project text documents (`complete-detail.md`, `ANSWERS.md`) but proven false by code. | Highlights falsehoods and outdated documentation that must never be copied into reports. |
| `[PROPOSED]` | Recommended architectural fix, test case, or academic requirement generated by the analyst. | Clearly identified recommendations; never presented as existing codebase artifacts. |
| `[UNVERIFIED]` | Insufficient evidence in workspace to declare true or false. | Flagged with exact missing command/access needed. |

---

## 0.4 Quick Facts Sheet (Executive Summary for Downstream AI)

- **System Type:** Web-based centralized sports registry for national cricket teams, squad submissions, and player profiles.
- **Frontend Architecture:** Static HTML served by Flask via `send_from_directory()`. Vanilla JavaScript (ES6+) with native `fetch()`. **Zero template engine: No Jinja2 rendering.**
- **Backend Architecture:** Python 3.14 + Flask 3.1.2 microservice REST API. Single-process server running `app.run(port=5001, debug=True, host='127.0.0.1')`.
- **Database Architecture:** SQLite 3.50.4 running in **WAL mode** (`PRAGMA journal_mode = WAL`), foreign keys active (`PRAGMA foreign_keys = ON`), busy timeout 5000 ms (`PRAGMA busy_timeout = 5000`). Database schema version: **14** (`schema_version` table).
- **Application Tables:** Exactly **15 application tables** plus internal `sqlite_sequence`: `Players`, `Series`, `SeriesSquadPlayers`, `SeriesTeams`, `Squad`, `SquadSubmission`, `Team`, `app_settings`, `audit_log`, `change_log`, `contact_messages`, `invitations`, `schema_version`, `sessions`, `users`.
- **Database Triggers:** Exactly **2 active triggers** on `SeriesSquadPlayers`:
  1. `trg_squad_player_in_team`: Prevents inserting a player who does not belong to the enrolled team.
  2. `trg_squad_not_locked`: Aborts insert with message `'squad is final and locked'` if `SquadSubmission.status = 'final'`.
- **Roles:** Exactly 3 authenticated roles (`fan`, `manager`, `admin`) plus unauthenticated `Guest`.
- **Public Endpoints:** Exactly 7 endpoints require no token: `POST /api/login`, `POST /api/register`, `GET /api/invitations/<token>`, `POST /api/register/manager`, `GET /api/settings`, `POST /api/contact`, `GET /api/events`. All other 45 endpoints require `Authorization: Bearer <token>`.
- **Guest Access:** Guests **cannot read any registry data** (teams, players, rosters, series, squads, statistics). Attempting to browse pages redirects to `landing.html` via `shell.js`. Attempting API calls returns HTTP 401.
- **Password Security:** Hashes generated using `werkzeug.security.generate_password_hash(pw, method='pbkdf2:sha256')` (1,000,000 iterations). 111 active accounts use PBKDF2; 14 legacy seed accounts use Scrypt.
- **Session Security:** 32-byte URL-safe cryptographically secure random token (`secrets.token_urlsafe(32)`). **Only the SHA-256 hash is stored in `sessions.tokenHash`**. Expiration is 7 days with sliding renewal when `lastSeen` is older than 1 hour.
- **Manager Invitations:** Cryptographic token generated by admin (`secrets.token_urlsafe(32)`), stored as SHA-256 hash in `invitations.tokenHash`. Expiration is 3 days (`datetime('now', '+3 days')`). Single-use atomic update. Enforces strictly **one open invitation per team** and **one active manager per team** via partial unique indexes.
- **Squad Engine Rules:**
  - Client (Browser): Enforces 11 to 25 players, exactly 1 team, and at least 1 wicketkeeper before allowing final submission.
  - Server (Flask): Enforces maximum 30 players (`clean_player_ids > 30`), minimum 11 players on final submit (`len < 11`), team ownership check. **Server DOES NOT check wicketkeeper count or 25 player cap.**
  - Database: Enforces player team ownership and lock immutability (`trg_squad_not_locked`).
  - States: `pending` -> `draft` -> `final`. Once `final`, a squad is permanently immutable (no unlock route exists).
- **Data Inventory:**
  - `Players`: Exactly 250 players (25 players per team across 10 national teams).
  - `Team`: Exactly 11 rows (10 official national teams + 1 test artifact "South Africa" with 0 players).
  - `Series`: 129 rows in database (101 runtime/test series, 28 explicit test artifacts).
  - `users`: Exactly 125 users (1 admin, 4 managers, 120 fans, including 47 security test attackers).
  - `Squad`: 10 rows (1 all-format squad record per national team).
  - `SquadSubmission`: 230 rows (draft: 28, final: 87, pending: 115).
- **Out-of-Scope Capabilities (Explicitly Absent):** Live match scoring, ball-by-ball updates, tournament match scheduling, ticket sales, player career statistics (matches/runs/wickets removed in v12), ICC world rankings, series start/end dates, series status transitions (upcoming/running/finished removed in v13), captaincy UI selection, tournament deadlines, squad unlocking, notifications system (inbox dropped in v14), password reset by email, CSRF protection, HTTPS encryption.

---

## 0.5 Chunking Guide for Downstream AI Chatbots

| Report Chapter (UET Lahore SRS Prototype) | Primary Dossier Parts to Paste | Secondary Parts (for Context) | Key IDs to Extract |
|---|---|---|---|
| **Front Matter, Title & Abstract** | Part 0, Part 1, Part 21.1 | Part 2 | `ACC-001` to `ACC-004`, `DATA-001` to `DATA-015` |
| **Section 1: Introduction & Vision** | Part 1, Part 21.2 | Part 22 | `DEC-001` to `DEC-010` |
| **Section 2: Problem Statement & Objectives** | Part 1, Part 12, Part 21.2 | Part 20 | `RULE-001` to `RULE-015`, `GAP-001` to `GAP-010` |
| **Section 3: Project Scope & Boundaries** | Part 1, Part 21.2 | Part 19 | What exists vs What does not |
| **Section 4: Tools & Technologies** | Part 2, Part 17, Part 21.2 | Part 3 | Python 3.14, Flask 3.1, SQLite WAL, Pillow, Playwright |
| **Section 5: System Design & Architecture** | Part 2, Part 9, Part 10, Part 21.2 | Part 8 | DDL, Triggers, ER Diagram, Transactions |
| **Section 6: Related Work / Competitor Analysis**| Part 21.2 | Part 1 | External comparative analysis |
| **Section 7: Team Tasks & 8: Timeline** | Part 21.2 | - | Student fill templates |
| **Section 9: Data Gathering Approach** | Part 9, Part 21.2 | Part 3 | Seed data origins and real dataset profile |
| **Requirements 1.1: Functional Requirements** | Part 21.3, Part 4, Part 11 | Part 12, Part 13 | `FR-01-01` to `FR-01-07`, `FR-02-01` to `FR-02-07`, `FR-03-01` to `FR-03-06` |
| **Requirements 1.2: Non-Functional Requirements**| Part 16, Part 21.3 | Part 15, Part 18 | `NFR-01` to `NFR-07` |
| **Requirements 1.3 to 1.8: Business Rules & Interfaces**| Part 12, Part 15, Part 21.3 | Part 7, Part 11 | `BR-01` to `BR-06`, `BRULE-01` to `BRULE-07` |
| **Design Specifications: 14 Wireframes** | Part 6, Part 21.4 | Part 17 | ASCII layouts, Element tables 1 to 14 |
| **Design Specifications: 9 Use Cases** | Part 13, Part 21.4 | Part 11, Part 12 | `UC-01` to `UC-09` (2-column format) |
| **Design Specifications: 20 User Stories** | Part 21.4 | Part 4 | `US-ADM-01` to `US-FAN-06` |
| **Design Specifications: 3 Storyboards** | Part 5, Part 21.4 | Part 13 | Mermaid navigation flowcharts |
| **Testing & Traceability Matrix** | Part 18, Part 25 | Part 21.3 | Test cases, pytest execution proof, FR traceability |

---

## 0.6 Errata Table (Discrepancies Against Initial Baseline)

| Item # | Baseline Claim (from Prompt Section 4) | Verified Ground Truth in Live Workspace | Evidence / Proof | Reason for Discrepancy |
|---|---|---|---|---|
| ERR-01 | Python 3.14.2, Flask 3.1.2, Werkzeug 3.1.4, SQLite 3.50.4, Pillow 13.0.0, pytest 9.1.1 | **Confirmed Exactly**. | `CMD: python -V`, `importlib.metadata.version` | Matches baseline perfectly. |
| ERR-02 | Total Series: ~121 or 125 | **Exactly 129 series** in SQLite database table `Series`. | `SQL: SELECT COUNT(*) FROM Series -> 129` | Previous verification rounds created additional test series without cleaning up. |
| ERR-03 | Total Users: ~118 or 122 | **Exactly 125 users** in SQLite database table `users`. | `SQL: SELECT COUNT(*) FROM users -> 125` | Security rate limit tests created 47 `attacker_...` test accounts, plus 72 automated test fans. |
| ERR-04 | Total Application Tables: 15 | **Confirmed Exactly 15 tables** (+ `sqlite_sequence`). | `SQL: SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' -> 15` | Baseline accurate. Table names mix PascalCase and snake_case. |
| ERR-05 | Role Colors: `#b7ff2a`, `#38bdf8`, `#fbbf24`, `#fb7185` | **Real colors in `app.css`:** Batsman `#B7FF2A`, Bowler `#F87171`, All-Rounder `#38BDF8`, Wicket-Keeper `#C084FC`. | `app.css:7210-7335` | Baseline had incorrect hexadecimal color values from an unverified draft. |
| ERR-06 | Automated test runtime: ~62 seconds | **Real isolated pytest runtime: 33.34 seconds** (17 tests: 16 passed, 1 skipped). | `dossier_work/pytest_results.txt: 16 passed, 1 skipped in 33.34s` | Faster test execution on modern SSD/CPU in temporary isolated directory. |
| ERR-07 | Series status lifecycle tests | **1 test skipped:** `test_series_status_transitions_and_terminal` is skipped with reason `"Series status decommissioned and removed from DB per user request"`. | `tests/test_rbac_constraints.py:471` | Migration 13 removed `status` column from `Series` table. |
| ERR-08 | Admin page guard checks `user.role !== 'Admin'` | **Fixed in code:** Guard uses `(user.role \|\| '').toLowerCase() !== 'admin'`, so admins pass without error. | `admin.html:20-25` | Older report cited obsolete un-normalized code that had already been resolved. |
| ERR-09 | Password placeholder on signup page | **Client placeholder says 6 characters, backend enforces 8 characters:** `signup.html:83` says `At least 6 characters`; `rbac.py:12` rejects `< 8` chars. | `signup.html:83`, `rbac.py:12` | Mismatch between UI copy and backend API validation schema. |

---

## 0.7 Removed or Unsupported Claims Table (Stale Claims Disproven)

| Claim # | Stale Claim from Older Documents | Verdict | Verified Status & Hard Evidence in Codebase |
|---|---|---|---|
| STALE-01 | 12, 13, or 16 database tables | **REFUTED** | Exactly 15 application tables exist in `sqlite_master`. (`dossier_work/db_copy.sqlite`) |
| STALE-02 | 64-character hex session token; invitation valid 7 days | **REFUTED** | Session token is URL-safe base64 32 bytes (`token_urlsafe(32)`, 43 chars); invitations expire in **3 days** (`datetime('now', '+3 days')`). (`rbac.py:41`, `app.py:342`) |
| STALE-03 | Admin redirects to Console / Manager to Series upon login | **REFUTED** | **All authenticated roles redirect to `index.html`** upon successful login; logout always redirects to `login.html`. (`auth.js:63`, `shell.js:14`) |
| STALE-04 | Career batting runs, wickets taken, averages, ICC rankings | **REFUTED** | Columns `matchesPlayed`, `runsScored`, `wicketsTaken` were **permanently dropped** in Migration 12. No career statistics or ICC rankings exist anywhere. (`migrations.py:346-358`) |
| STALE-05 | "Squad Strength rating" calculated from player ranking algorithms | **REFUTED** | Squad Strength in UI is literally just the raw player count (`squad.length`). (`series.js:6112`, `#sv-stat-total`) |
| STALE-06 | Tournament match deadlines, admin unlock of finalized squads, captain/vice-captain UI | **REFUTED** | No deadline fields exist; no squad unlock endpoint exists; final squads are locked forever; captaincy fields in DB are ignored by UI and API. (`series.js`, `app.py:1120`) |
| STALE-07 | Notification inbox, bell badge, notifications table | **REFUTED** | `notifications` table was **permanently dropped** in Migration 14. No notification bell or UI exists. (`migrations.py:378-385`) |
| STALE-08 | Admin audit-log viewer UI, admin table of all registered users | **REFUTED** | `audit_log` table exists in DB, but **no frontend page or API endpoint reads or displays audit logs**. (`app.py`, `admin.html`) |
| STALE-09 | Admin Player/Team Editor and Admin Series Management pages | **REFUTED** | No separate admin management pages exist. Admin creates/edits teams on `teams.html`, players on `players.html`, and series on `series.html`. `admin.html` manages manager invitations and site branding only. (`admin.html`) |
| STALE-10 | Roster page rendered in four separated vertical role sections | **REFUTED** | Roster is a single unified grid with horizontal interactive role filter pills (`All`, `Batsman`, `Bowler`, `All-Rounder`, `Wicket-Keeper`). (`roster.html`, `roster.js`) |
| STALE-11 | Player modal fetches data via dynamic JSON API call on click | **REFUTED** | Player modal populates synchronously from memory (`allPlayers` cache loaded at page initialization). (`players.js:145`, `roster.js:180`) |
| STALE-12 | Only Admin can edit player profiles | **REFUTED** | Team managers can edit players belonging to their own team (`app.py:812`, `test_manager_cannot_modify_other_team_players`). |
| STALE-13 | Server enforces 11 to 25 players and at least 1 wicketkeeper | **REFUTED** | Server only enforces minimum 11 on submit and maximum 30. Wicketkeeper check and 25-player cap are enforced **only in frontend JavaScript**. (`app.py:1130`) |
| STALE-14 | Fully offline / zero third-party network reliance | **REFUTED** | Application relies on Google Fonts CDN (`fonts.googleapis.com`) and FlagCDN (`flagcdn.com`) for country flags. (`navbar.css`, `series.js:2120`) |
| STALE-15 | 5 MB upload limit; server binds to 0.0.0.0 | **REFUTED** | Upload limit is **3 MB** (`media.py:MAX_UPLOAD_SIZE = 3 * 1024 * 1024`); Flask binds to `127.0.0.1:5001`. (`app.py:1530`) |
| STALE-16 | Seeded fan `fan@cricket.org`, admin email `admin@cricket.org` | **REFUTED** | Admin email is `admin@cricket.com`. Only real non-test fan is `sflegend43@gmail.com`. No `.org` emails exist in active seed data. (`dossier_work/inspect_users.py`) |
| STALE-17 | Ireland Cricket Team row in database | **REFUTED** | Exactly 10 real national teams + 1 test artifact ("South Africa" without players) exist. Ireland does not exist in DB. (`SQL: SELECT teamName FROM Team`) |
| STALE-18 | `platform_settings` table | **REFUTED** | The table is named `app_settings` (columns: `key`, `value`, `updatedBy`, `updated`). (`full_schema.json`) |
| STALE-19 | `Team.captain` column in database | **REFUTED** | `Team` table has columns `teamName`, `country`, `headCoach`, `managerName`, `teamType`, `teamLogo`, `countryLogo`, `flagPath`. There is no `captain` column. (`full_schema.json`) |
| STALE-20 | Guests can browse teams and players | **REFUTED** | All registry data endpoints return 401 Unauthorized; `shell.js` redirects unauthenticated visitors to `landing.html`. (`shell.js:43`, `test_rbac_constraints.py:79`) |
| STALE-21 | Hyphenated role strings stored in database (`All-Rounder`) | **REFUTED** | Stored database values are strictly PascalCase: `AllRounder`, `Batsman`, `Bowler`, `WicketKeeper`. Hyphenated versions are UI labels only. (`SQL: SELECT DISTINCT playerRole FROM Players`) |

---

## 0.8 Open Conflicts Resolved (Conclusive Verdicts)

| # | Conflict Question | Conclusive Verdict & Verified Behavior | Exact Evidence |
|---|---|---|---|
| **C-01** | **Team Deletion Behavior** | `delete_team()` has **four 409 pre-flight blockers**. Deletion is prevented with HTTP 409 if the team participates in a series, has players, has a manager account, or has pending invitations. Cascades only occur if all 4 checks pass. | `app.py:605-625` (`blockers = {'participates in a series': ..., 'has players assigned': ..., 'has a manager account': ..., 'has invitations': ...}`) |
| **C-02** | **Accurate Row Counts** | - **Users:** Exactly **125** total (1 admin, 4 managers, 1 real fan, 47 security test attackers, 72 automated test fans).<br>- **Series:** Exactly **129** (101 runtime/test series, 28 explicit test artifacts).<br>- **Players:** Exactly **250** (exactly 25 per national team across 10 teams).<br>- **Squad Table:** Exactly **10** rows (1 per national team, all-format).<br>- **Team Table:** Exactly **11** rows (10 real + 1 test artifact). | `SQL: SELECT COUNT(*) FROM <table_name>` executed against database snapshot copy. |
| **C-03** | **Upload Transport & Size** | Multipart form data (`request.files['file']`). **Maximum upload limit is 3 MB** (`3 * 1024 * 1024` bytes). Base64 JSON upload is completely absent from backend routes. Re-encodes to PNG/JPEG and strips EXIF metadata. | `media.py:9-12`, `app.py:225`, `app.py:285`, `app.py:625`, `app.py:850` |
| **C-04** | **Rate Limiting Thresholds** | - **Login:** 6 attempts per 60 seconds per IP+Email pair (`max_attempts=6, window_sec=60`).<br>- **Registration:** 5 attempts per 60 seconds per IP (`max_attempts=5, window_sec=60`).<br>- **Contact Form:** **NO rate limit exists.** | `app.py:115`, `app.py:165`, `app.py:1500`, `rbac.py:18-30` |
| **C-05** | **Squad Statuses & Badges** | Database stores: `'pending'`, `'draft'`, `'final'`.<br>Frontend badge mapping (`series.js`):<br>- `final` or `finalized` -> **Finalized** (green badge)<br>- `submitted` -> **Submitted** (blue badge)<br>- `draft` or `count > 0` -> **Draft** (yellow badge)<br>- other / 0 count -> **Not started** (grey badge) | `app.py:1145`, `series.js:643-655`, `series.js:const SQL = {...}` |
| **C-06** | **Squad Modal Capabilities** | - **Captain/Vice-Captain:** **Completely absent from UI and JS**. Mentions in `series.html` and `series.js` = 0.<br>- **Squad Select Modal:** Renders split pane, search, role filters, 11-25 counter, save draft, submit.<br>- **Squad View Modal:** Renders team tabs, search, role cards, composition meter bar ("Squad Mix" with remainder math), zero-scroll layout. | `series.html:150-250`, `series.js:4000-6300` |
| **C-07** | **True Modal & Element IDs** | - Teams: `#addTeamModal`, `#editTeamModal`, `#deleteTeamModal`.<br>- Players: `#addModal`, `#editModal`, `#deleteModal`, `#playerCardModal`.<br>- Series: `#seriesFormModal` (title `#seriesModalTitle`), `#squadSelectModal`, `#squadViewModal`, `#deleteSeriesModal`.<br>- Landing: `#contactModal`. Dashboard: `#squadsModal`, `#seriesModal`. | `page_elements.json`, `teams.html`, `players.html`, `series.html` |
| **C-08** | **Teams Page Elements** | Filter pills (Men/Women) **do not exist**. Captaincy field **does not exist**. Win/loss **does not exist**. Card shows: background flag, type label ("National Team"), crest medal, team title, country flag+name, coach name, View Roster button with player count. | `teams.html:30-80`, `teams.js:320-360` |
| **C-09** | **Signup Flow & Redirect** | `signup.html` loads `navbar.js` and `signup.js` (`auth.js` is NOT loaded). On successful 200 registration, `signup.js` redirects to `login.html` (`window.location.href = 'login.html'`). It does **not** log the user in. | `signup.html:137-138`, `signup.js:113` |
| **C-10** | **Admin Page Guard** | `admin.html` uses `(user.role \|\| '').toLowerCase() !== 'admin'`. Lowercase admin passes guard successfully. Non-admins receive `alert('Access restricted to System Administrators.')` and are redirected to `index.html`. HTML route itself is statically served without server-side authentication. | `admin.html:20-25`, `app.py:48-52` |
| **C-11** | **Guest Access & Mismatch** | Unauthenticated guests cannot browse any registry data. `shell.js` redirects to `landing.html`. API data routes return HTTP 401. Landing page CTA links point to `signup.html` and `login.html`; there is no public team browsing. | `shell.js:43`, `test_rbac_constraints.py:79-88`, `landing.html` |
| **C-12** | **Audit Log Foreign Key** | `audit_log` table has **NO foreign keys** (`audit_log.userID` is a raw integer). Rows are **permanently preserved** when users or managers are deleted; they are not cascaded or nulled. | `full_schema.json`, `migrations.py:274-282` |
| **C-13** | **Password Hash Algorithms** | 111 users use `pbkdf2:sha256:1000000`; 14 legacy users use `scrypt:32768:8:1`. **No active code path creates Scrypt hashes**; all new users and password updates call `generate_password_hash(..., method='pbkdf2:sha256')`. | `rbac.py:15`, `db_analysis.json` |
| **C-14** | **API Response Status Codes** | - `POST /api/register` returns **200 OK** (not 201), body `{'success': True, 'message': 'Account created successfully'}`. Token is NOT returned.<br>- `POST /api/series` returns **200 OK** (not 201), body `{'success': True, 'seriesID': id}`.<br>- `POST /api/admin/managers/invite` returns **201 Created**.<br>- `POST /api/register/manager` returns **201 Created**. | `app.py:135`, `app.py:345`, `app.py:375`, `app.py:1005` |
| **C-15** | **Player API Pagination** | `GET /api/players` returns a single flat JSON array of all matching player objects. It has **no pagination** (no `page`, no `limit`, no total pages count). | `app.py:770-805` |
| **C-16** | **Profile Update Parameters** | `PUT /api/me` accepts **both `fullname` AND `email`**. It validates email format and returns 409 if duplicate. It explicitly rejects `role`, `teamName`, `status` with HTTP 400. | `app.py:195-215` |
| **C-17** | **Stored Value Normalization** | - Roles: Stored as PascalCase (`Batsman`, `Bowler`, `AllRounder`, `WicketKeeper`).<br>- Batting Positions: Stored synchronously in both `battingPosition` (`TOP_ORDER`, `MIDDLE_ORDER`, `LOWER_ORDER`, `TAIL`) and `battingOrder` (`Top Order`, `Middle Order`, `Lower Order`, `Tail`). Handled by `normalize_batting_pos()` and `display_batting_pos()`. | `app.py:740-760`, `players.js:180` |
| **C-18** | **Dead Code Status** | `transitions.js`, `DataSync`, `ball-recorded`, `match-completed`, SSE `/api/events`, outbox `/api/changes`, ticket purchase `/api/events/ticket`, legacy `/api/auth/me`, `/assignment`, and seed endpoints `/api/seed`, `/api/dev/reset` are **100% dead code** unused by active UI pages. | `check_dead_code.py` |
| **C-19** | **Hard-Coded Defaults** | - `navbar.js:79`: fallback manager team `'Pakistan Cricket Team'`.<br>- `series.js:4038`: fallback crest `'images/teams/pakistan-cricket-logo.png'`.<br>- External URLs: FlagCDN (`https://flagcdn.com/w80/`), Google Fonts.<br>- Flask defaults: `127.0.0.1:5001`. | `navbar.js:79`, `series.js:4038`, `app.py:1530` |
| **C-20** | **Screenshot Inventory** | Exactly 18 UI verification screenshots exist in `scratch/shots/` verifying squad selection modals, zero-scroll behavior, and zoom levels. 41 prototype JPEG pages exist in `SRS Report/` representing the car showroom prototype. | `scratch/shots/`, `SRS Report/` |
