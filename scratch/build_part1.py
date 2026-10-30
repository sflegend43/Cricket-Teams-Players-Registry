# Part 1: Header, Section 1, Section 2, Section 3, Section 4
import os

out_path = os.path.join('srs_analysis', 'ANSWERS.md')
os.makedirs('srs_analysis', exist_ok=True)

with open(out_path, 'w', encoding='utf-8') as f:
    f.write("""# VERIFICATION QUESTIONNAIRE: Cricket Team & Player Registry System
# Comprehensive Evidence-Backed Verification Answers (Q1 - Q94)

**Date of Verification:** October 26, 2026  
**Verification Environment:** Windows 10/11, Python 3.14.2, Flask 3.1.2, SQLite 3.50.4, pytest 9.1.1, Playwright 1.64.1  
**Database File:** `cricket_stats.db` (Schema Version: 14)  
**Live Application Target:** `http://127.0.0.1:5001`  

---

## 1. Top Verification Metadata

### 1.1 Workspace Directory Tree (Level 3)
```text
C:\\Users\\E-TIME\\Cricket Team & Player Registry
├── [ACTIVE RUNTIME & CORE CONFIG]
│   ├── app.py                      (Main Flask backend application & routing engine)
│   ├── rbac.py                     (Role-Based Access Control, session crypto & validation)
│   ├── migrations.py               (Database migrations engine, v1 to v14)
│   ├── media.py                    (Pillow image validation, EXIF stripping & secure storage)
│   ├── cricket_stats.db            (Live SQLite production database, WAL mode)
│   ├── requirements.txt            (Core Python dependency definitions)
│   ├── Start_App.bat               (Windows startup script with crash recovery loop)
│   └── AGENTS.md                   (Agent runtime instructions & skills specification)
├── [FRONTEND PAGES & HTML]
│   ├── landing.html                (Public unauthenticated landing page)
│   ├── index.html                  (Authenticated user dashboard)
│   ├── login.html                  (User authentication page)
│   ├── signup.html                 (Fan account registration page)
│   ├── register-manager.html       (Manager token onboarding registration page)
│   ├── teams.html                  (National teams directory & management)
│   ├── roster.html                 (Team roster explorer with interactive table)
│   ├── players.html                (Global player registry with player profile modal)
│   ├── series.html                 (Series tournament hub with squad drafting modals)
│   ├── admin.html                  (Admin management console: manager invites & branding)
│   └── profile.html                (Authenticated user profile & avatar management)
├── [FRONTEND STYLES & ASSETS]
│   ├── app.css                     (Unified application design system, 24,389 lines)
│   ├── login.css                   (Auth form styling)
│   ├── navbar.css                  (Header navigation styling)
│   ├── cricket_anim.css            (Hero banner keyframe animations)
│   ├── batsman.png, dummy.png, stadium_bg.png, stadium-motion.png
│   └── images/
│       ├── crests/                 (National team crest icons)
│       ├── flags/                  (Country flag PNG assets)
│       ├── players/                (Player roster portrait images)
│       └── uploads/                (User uploads: avatars, players, flags, branding)
├── [FRONTEND LOGIC & CLIENT MODULES]
│   ├── navbar.js                   (Role-aware navigation header & drawer component)
│   ├── shell.js                    (Client session token guard & toast notification system)
│   ├── auth.js                     (Auth state persistence helpers)
│   ├── login.js                    (Login form submission & remember-me handling)
│   ├── signup.js                   (Fan registration form handler)
│   ├── teams.js                    (Teams directory management & logo uploads)
│   ├── roster.js                   (Team roster filtering, featured player & CSV export)
│   ├── players.js                  (Player registry, client filtering & detail card modal)
│   ├── series.js                   (Series hub, squad selection, view squad mix & modals)
│   ├── transitions.js              (View transitions & multi-tab BroadcastChannel sync)
│   ├── logic.js                    (Dashboard KPI counters & quick actions)
│   ├── enhance.js                  (UI enhancement utilities)
│   ├── parallax.js                 (Landing page parallax motion)
│   └── cricket_scene.js            (Canvas animation module)
├── [AUTOMATED TESTS]
│   └── tests/
│       └── test_rbac_constraints.py (Comprehensive 17-point RBAC verification suite)
├── [ANALYSIS & EVIDENCE ARTIFACTS]
│   ├── srs_analysis/
│   │   ├── ANSWERS.md              (This verification document)
│   │   └── screenshots/            (14 captured Playwright verification screenshots)
│   └── verification/
│       └── anti_gravity_verification_questions.md (Source questionnaire)
└── [UNUSED / HISTORICAL / SCRATCH DIRECTORIES]
    ├── backups/                    (Previous database backups)
    ├── components/                 (Legacy prototype components)
    ├── console/, Create Series/, Dash Board/, Data Seed/, lib/, login update/, New folder/, new page/, Player Card/, Player Page/, Player select/, Players Pics/, series page/, series squad/, Team Directory/ (Reference UI mockups)
    ├── SRS Report/                 (Legacy SRS prototype format sample)
    └── scratch/                    (Automated fact-finding scripts & verification runners)
```

### 1.2 List of Files Read
- `app.py`, `rbac.py`, `migrations.py`, `media.py`, `requirements.txt`, `Start_App.bat`
- `cricket_stats.db` (direct schema & record inspection via SQLite driver)
- `admin.html`, `landing.html`, `index.html`, `login.html`, `signup.html`, `register-manager.html`, `teams.html`, `roster.html`, `players.html`, `series.html`, `profile.html`
- `navbar.js`, `shell.js`, `login.js`, `signup.js`, `teams.js`, `roster.js`, `players.js`, `series.js`, `logic.js`, `auth.js`, `transitions.js`, `enhance.js`
- `app.css`, `login.css`, `navbar.css`, `cricket_anim.css`, `style.css`
- `tests/test_rbac_constraints.py`
- `verification/anti_gravity_verification_questions.md`

### 1.3 List of Files That Could Not Be Read
- None. Every file inspected across source code, database, and templates was accessible.

### 1.4 Commands Run During Verification
- `python scratch/gather_sec1.py` (runtime versions, dependencies, startup script)
- `python scratch/gather_sec2.py` (sqlite_master dump, row counts, DDL, trigger/index dump, schema_version history)
- `python scratch/gather_sec3.py` (password hashing algorithms, session generation, throttling, auth routes)
- `python scratch/count_lines.py` (exact line counts of all backend, frontend, style, and markup files)
- `python scratch/check_cdns.py` (rigorous external CDN/URL scanning across all frontend assets)
- `python scratch/check_fks.py` (foreign key constraints, ON DELETE rules, cascade traces)
- `node scratch/inspect_view_modal_metrics.js` (Playwright metric verification of modal overflow & zero-scroll layout)
- `node scratch/capture_srs_screenshots.js` (Playwright full-spectrum visual capture across Guest, Fan, Manager, Admin)
- `pytest tests/test_rbac_constraints.py` (full execution of the 17-point test suite: 16 passed, 1 skipped)

---

## SECTION 1: Project and technology

### Q1
**Answer:** The project structure consists of active runtime modules (`app.py`, `rbac.py`, `migrations.py`, `media.py`, `cricket_stats.db`), 11 active frontend HTML pages, 14 client JS modules, 4 stylesheets (`app.css`, `login.css`, `navbar.css`, `cricket_anim.css`), assets (`images/` with crests, flags, portraits, uploads), automated test suite (`tests/test_rbac_constraints.py`), and documentation. Several leftover/prototype directories exist from earlier design phases (`backups/`, `components/`, `console/`, `Create Series/`, `Dash Board/`, `Data Seed/`, `lib/`, `login update/`, `New folder/`, `new page/`, `Player Card/`, `Player Page/`, `Player select/`, `Players Pics/`, `series page/`, `series squad/`, `Team Directory/`, `SRS Report/`, `cricket.db`, `cricket_stats.db.backup_plan2`, `style.css`, and root scratch scripts).
**Evidence:** `tree_analysis.py` scan across workspace root. Active app routes in `app.py:55-98` and `1527` specifically serve only the 11 designated HTML pages from root.
**Status:** VERIFIED
**Notes:** Legacy folders are completely untouched by the running Flask server or frontend fetch calls.

### Q2
**Answer:** Exact runtime versions:
- Python: `3.14.2` (`tags/v3.14.2:df79316, Dec 5 2025, 17:18:21 [MSC v.1944 64 bit (AMD64)]`)
- Flask: `3.1.2`
- Werkzeug: `3.1.4`
- SQLite (`sqlite3.sqlite_version`): `3.50.4`
- pytest: `9.1.1`
- Pillow (PIL): `13.0.0`
- Playwright (CLI / playwright-core): `1.64.1` (installed via npm/npx using local Chrome binary `C:/Program Files/Google/Chrome/Application/chrome.exe`).
`requirements.txt` defines: `flask>=3.0,<4.0`, `werkzeug>=3.0,<4.0`, `pillow>=10.0`, `pytest>=8.0`.
Imports vs requirements: Python standard library packages (`sqlite3`, `secrets`, `hashlib`, `datetime`, `re`, `uuid`, `time`, `os`, `sys`) are used without needing external requirements. `playwright-core` is a Node.js test dependency rather than a Python package.
**Evidence:** Execution of `python scratch/gather_sec1.py`, `requirements.txt` content, and `npx playwright --version`.
**Status:** VERIFIED
**Notes:** None.

### Q3
**Answer:** The application does **NOT** use Jinja2 templates (`render_template` is never called, and no `templates/` folder exists). The application acts as a single-page/multi-page hybrid serving raw static `.html` files via Flask's `send_from_directory(BASE_DIR, '<filename>.html')` and `@app.route('/<path:path>')`.
Every page serving route in `app.py`:
- `@app.route('/')` -> `serve_root()` -> `send_from_directory(BASE_DIR, 'landing.html')`
- `@app.route('/landing')` & `/landing.html` -> `serve_landing()` -> `send_from_directory(BASE_DIR, 'landing.html')`
- `@app.route('/dashboard')` & `/index.html` -> `serve_dashboard()` -> `send_from_directory(BASE_DIR, 'index.html')`
- `@app.route('/roster')` & `/roster.html` -> `serve_roster()` -> `send_from_directory(BASE_DIR, 'roster.html')`
- `@app.route('/teams/<path:team_name>/roster')` -> `serve_team_roster_route(team_name)` -> `send_from_directory(BASE_DIR, 'roster.html')`
- `@app.route('/series')` & `/series.html` -> `serve_series()` -> `send_from_directory(BASE_DIR, 'series.html')`
- `@app.route('/admin')` & `/admin.html` -> `serve_admin()` -> `send_from_directory(BASE_DIR, 'admin.html')`
- `@app.route('/profile')` & `/profile.html` -> `serve_profile()` -> `send_from_directory(BASE_DIR, 'profile.html')`
- `@app.route('/register-manager')` & `/register-manager.html` -> `serve_register_manager()` -> `send_from_directory(BASE_DIR, 'register-manager.html')`
- `@app.route('/<path:path>')` -> `serve_file(path)` -> `send_from_directory(BASE_DIR, path)` (serves `login.html`, `signup.html`, `teams.html`, `players.html`, JS, CSS, and media assets).
**Evidence:** `app.py:55-102` and `app.py:1527-1529`. `grep render_template *.py` yields 0 hits.
**Status:** VERIFIED
**Notes:** All dynamic client data rendering is performed client-side using JavaScript `fetch()` calls returning JSON.

### Q4
**Answer:** The app starts on host `127.0.0.1` (or `localhost`), port `5001`.
- Exact start command: `python app.py` (or `python app.py --port 5001`).
- `Start_App.bat` script executes:
  1. Sets window title to `CricketStats Pro Server`.
  2. Opens browser automatically via `start "" http://localhost:5001/index.html`.
  3. Enters an infinite supervision loop (`:loop`) executing `python app.py`.
  4. If `app.py` stops or crashes, displays an alert, pauses for 5 seconds (`timeout /t 5 >nul`), and restarts `python app.py`.
**Evidence:** `app.py:1531-1532` (`if __name__ == '__main__': app.run(port=5001, debug=True)`) and exact inspection of `Start_App.bat:1-23`.
**Status:** VERIFIED
**Notes:** None.

### Q5
**Answer:**
- Upload Limit: Maximum file size is **3 MB** (`3 * 1024 * 1024` bytes = 3,145,728 bytes).
- Accepted File Types: `.png`, `.jpg`, `.jpeg`, `.webp`. SVG files are explicitly rejected.
- Categories & Dimensions:
  - Portraits (`player`): max dimensions 600x800px, saved to `images/uploads/players/`.
  - Avatars (`avatar`): max dimensions 512x512px, saved to `images/uploads/avatars/`.
  - Flags (`flag`): max dimensions 400x300px, saved to `images/uploads/flags/`.
  - Branding Logo (`branding`): max dimensions 512x512px, saved to `images/uploads/branding/`.
- Validation Location: Validated on **both** frontend and backend:
  - Frontend: File inputs specify `accept="image/png,image/jpeg,image/webp"` (in `admin.html`, `teams.html`, `players.html`, `profile.html`).
  - Backend: Handled by `media.py:process_and_save_image()`. Checks extension against `ALLOWED_EXTENSIONS`, enforces `size <= MAX_UPLOAD_SIZE` via `seek(0, os.SEEK_END)`, verifies binary image integrity using `Pillow` (`Image.open().verify()`), strips EXIF metadata, resizes preserving aspect ratio via `LANCZOS`, and saves with a cryptographically random UUID filename (`uuid.uuid4().hex`).
**Evidence:** `media.py:8-32` and `media.py:37-90`; `app.py:222-239`, `app.py:286-306`, `app.py:623-640`, `app.py:844-862`.
**Status:** VERIFIED
**Notes:** None.

### Q6
**Answer:** The frontend uses **only two** external internet resources:
1. Google Fonts CDN:
   - `https://fonts.googleapis.com` & `https://fonts.gstatic.com`
   - Loaded families: `Inter` (weights 400, 500, 600, 700, 800) across all pages, plus `Cabinet Grotesk` (weights 700, 800, 900) on `admin.html`, `profile.html`, `register-manager.html`.
2. FlagCDN (fallback external image CDN):
   - `https://flagcdn.com/w80/${code}.png` and `https://flagcdn.com/24x18/${code}.png` used in `players.js`, `teams.js`, `roster.js`, and `series.js` as a fallback image source when local crest/flag assets are missing.
- **ZERO external JS libraries or script CDNs**: The application loads no external JavaScript frameworks, CDNs, or libraries (no jQuery, no React, no Bootstrap, no external analytics). All JS code is 100% vanilla JavaScript loaded locally.
**Evidence:** Execution of `scratch/check_cdns.py` scanning every `.html`, `.js`, and `.css` file.
**Status:** VERIFIED
**Notes:** None.

### Q7
**Answer:** Actual line counts (`wc -l` equivalent):
- Backend & Database Scripts:
  - `app.py`: `1,532` lines
  - `rbac.py`: `308` lines
  - `migrations.py`: `390` lines
  - `media.py`: `90` lines
- Stylesheet:
  - `app.css`: `24,389` lines
- Frontend JavaScript Modules:
  - `series.js`: `6,624` lines
  - `players.js`: `1,032` lines
  - `roster.js`: `598` lines
  - `teams.js`: `498` lines
  - `transitions.js`: `286` lines
  - `logic.js`: `263` lines
  - `navbar.js`: `251` lines
  - `login.js`: `135` lines
  - `signup.js`: `121` lines
  - `auth.js`: `82` lines
  - `enhance.js`: `54` lines
  - `shell.js`: `44` lines
  - `parallax.js`: `19` lines
  - `cricket_scene.js`: `6` lines
- Frontend HTML Pages:
  - `admin.html`: `1,839` lines
  - `landing.html`: `750` lines
  - `series.html`: `719` lines
  - `profile.html`: `336` lines
  - `index.html`: `252` lines
  - `roster.html`: `245` lines
  - `players.html`: `238` lines
  - `teams.html`: `207` lines
  - `register-manager.html`: `203` lines
  - `signup.html`: `140` lines
  - `login.html`: `132` lines
**Evidence:** Execution of `scratch/count_lines.py`.
**Status:** VERIFIED
**Notes:** None.

---

## SECTION 2: Database

### Q8
**Answer:** Output of `SELECT name, type FROM sqlite_master ORDER BY type, name;`:
```text
[index] ix_audit_log_created
[index] ix_change_log_seq
[index] ix_sessions_user
[index] sqlite_autoindex_Players_1
[index] sqlite_autoindex_SeriesSquadPlayers_1
[index] sqlite_autoindex_SeriesTeams_1
[index] sqlite_autoindex_SquadSubmission_1
[index] sqlite_autoindex_Squad_1
[index] sqlite_autoindex_Team_1
[index] sqlite_autoindex_app_settings_1
[index] sqlite_autoindex_invitations_1
[index] sqlite_autoindex_sessions_1
[index] sqlite_autoindex_users_1
[index] uq_one_active_manager_per_team
[index] uq_one_open_invite_per_team
[table] Players
[table] Series
[table] SeriesSquadPlayers
[table] SeriesTeams
[table] Squad
[table] SquadSubmission
[table] Team
[table] app_settings
[table] audit_log
[table] change_log
[table] contact_messages
[table] invitations
[table] schema_version
[table] sessions
[table] sqlite_sequence
[table] users
[trigger] trg_squad_not_locked
[trigger] trg_squad_player_in_team
```
**Evidence:** Direct query execution on `cricket_stats.db` via `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** `notifications` table and its associated indexes were dropped in Migration 14.

### Q9
**Answer:** Exactly **15** user/application tables exist (plus SQLite internal bookkeeping table `sqlite_sequence` = 16 total):
1. `Players` (250 rows)
2. `Series` (121 rows)
3. `SeriesSquadPlayers` (463 rows)
4. `SeriesTeams` (216 rows)
5. `Squad` (10 rows)
6. `SquadSubmission` (216 rows)
7. `Team` (11 rows)
8. `app_settings` (2 rows)
9. `audit_log` (1,656 rows)
10. `change_log` (922 rows)
11. `contact_messages` (0 rows)
12. `invitations` (0 rows)
13. `schema_version` (14 rows)
14. `sessions` (3 rows)
15. `users` (4 rows)

**Regarding `Squad` table:**
Yes, a table named `Squad` exists in `cricket_stats.db` with 10 rows.
Grep of all usages:
- In `app.py:1497-1507`: `GET /api/squads` executes `SELECT s.squadID, s.teamName, s.squadName, s.format, s.playerCount, t.country, t.headCoach, t.managerName FROM Squad s LEFT JOIN Team t ON s.teamName = t.teamName ORDER BY s.squadName ASC`.
- In tests: `tests/test_rbac_constraints.py:86` asserts `client.get('/api/squads').status_code == 401`.
- **Zero frontend usages:** No JavaScript file or HTML form calls `/api/squads` or reads/writes the `Squad` table. The modern series squad drafting engine completely uses `SeriesTeams`, `SquadSubmission`, and `SeriesSquadPlayers`. The `Squad` table is a legacy v1 artifact.
**Evidence:** SQLite query output and `grep` across all frontend files for `/api/squads` and `Squad`.
**Status:** VERIFIED
**Notes:** The `Squad` table is purely dormant.

### Q10
**Answer:** Full `CREATE TABLE` statements as stored in `sqlite_master` with exact row counts:
```sql
-- 1. Players (250 rows)
CREATE TABLE Players (
    playerID TEXT PRIMARY KEY,
    playerName TEXT NOT NULL,
    playerDOB TEXT NOT NULL,
    playerNationality TEXT NOT NULL,
    playerRole TEXT,
    teamName TEXT,
    playerPic TEXT,
    battingStyle TEXT,
    bowlingStyle TEXT,
    battingOrder TEXT DEFAULT 'Middle Order',
    battingPosition TEXT,
    portraitPath TEXT,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE SET NULL
);

-- 2. Series (121 rows)
CREATE TABLE Series (
    seriesID INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesName TEXT NOT NULL,
    seriesType TEXT NOT NULL,
    teamsCount INTEGER NOT NULL DEFAULT 2
);

-- 3. SeriesSquadPlayers (463 rows)
CREATE TABLE SeriesSquadPlayers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID INTEGER NOT NULL,
    teamName TEXT NOT NULL,
    playerID TEXT NOT NULL,
    isCaptain INTEGER DEFAULT 0,
    isViceCaptain INTEGER DEFAULT 0,
    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE,
    FOREIGN KEY (playerID) REFERENCES Players(playerID) ON DELETE CASCADE,
    UNIQUE(seriesID, teamName, playerID)
);

-- 4. SeriesTeams (216 rows)
CREATE TABLE SeriesTeams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID INTEGER NOT NULL,
    teamName TEXT NOT NULL,
    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE,
    UNIQUE(seriesID, teamName)
);

-- 5. Squad (10 rows)
CREATE TABLE Squad (
    squadID INTEGER PRIMARY KEY AUTOINCREMENT,
    teamName TEXT NOT NULL UNIQUE,
    squadName TEXT NOT NULL,
    format TEXT DEFAULT 'All-Format',
    playerCount INTEGER DEFAULT 25,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE
);

-- 6. SquadSubmission (216 rows)
CREATE TABLE SquadSubmission (
    seriesID    INTEGER NOT NULL,
    teamName    TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','draft','final')),
    submittedBy INTEGER REFERENCES users(id),
    updated     TEXT DEFAULT (datetime('now')),
    finalizedAt TEXT,
    PRIMARY KEY (seriesID, teamName),
    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE
);

-- 7. Team (11 rows)
CREATE TABLE Team (
    teamName TEXT PRIMARY KEY,
    country TEXT NOT NULL,
    headCoach TEXT,
    managerName TEXT,
    teamType TEXT DEFAULT 'National',
    teamLogo TEXT,
    countryLogo TEXT,
    flagPath TEXT
);

-- 8. app_settings (2 rows)
CREATE TABLE app_settings (
    key TEXT PRIMARY KEY,
    value TEXT,
    updatedBy INTEGER REFERENCES users(id),
    updated TEXT DEFAULT (datetime('now'))
);

-- 9. audit_log (1,656 rows)
CREATE TABLE audit_log (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    userID    INTEGER,
    action    TEXT NOT NULL,
    target    TEXT,
    detail    TEXT,
    ip        TEXT,
    created   TEXT DEFAULT (datetime('now'))
);

-- 10. change_log (922 rows)
CREATE TABLE change_log (
    seq         INTEGER PRIMARY KEY AUTOINCREMENT,
    entity      TEXT NOT NULL,
    entityKey   TEXT NOT NULL,
    action      TEXT NOT NULL,
    scopeTeam   TEXT,
    scopeUserID INTEGER,
    created     TEXT DEFAULT (datetime('now'))
);

-- 11. contact_messages (0 rows)
CREATE TABLE contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    submittedAt TEXT DEFAULT (datetime('now'))
);

-- 12. invitations (0 rows)
CREATE TABLE invitations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    teamName    TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
    email       TEXT NOT NULL COLLATE NOCASE,
    tokenHash   TEXT NOT NULL UNIQUE,
    createdBy   INTEGER NOT NULL REFERENCES users(id),
    createdAt   TEXT DEFAULT (datetime('now')),
    expiresAt   TEXT NOT NULL,
    usedAt      TEXT,
    usedBy      INTEGER REFERENCES users(id),
    revokedAt   TEXT
);

-- 13. schema_version (14 rows)
CREATE TABLE schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TEXT DEFAULT (datetime('now'))
);

-- 14. sessions (3 rows)
CREATE TABLE sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tokenHash   TEXT NOT NULL UNIQUE,
    userID      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created     TEXT DEFAULT (datetime('now')),
    expiresAt   TEXT NOT NULL,
    userAgent   TEXT,
    lastSeen    TEXT DEFAULT (datetime('now'))
);

-- 15. users (4 rows)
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
    createdBy   INTEGER REFERENCES users(id)
);
```
**Evidence:** Exact DDL query from `sqlite_master` via `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** Row counts reflect live state as of test suite execution.

### Q11
**Answer:** Full text of triggers and explicit indexes:

**Triggers (2):**
1. `trg_squad_not_locked`:
```sql
CREATE TRIGGER trg_squad_not_locked
BEFORE INSERT ON SeriesSquadPlayers
WHEN EXISTS (
    SELECT 1 FROM SquadSubmission
    WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE
      AND status = 'final'
)
BEGIN
    SELECT RAISE(ABORT, 'squad is final and locked');
END;
```
2. `trg_squad_player_in_team`:
```sql
CREATE TRIGGER trg_squad_player_in_team
BEFORE INSERT ON SeriesSquadPlayers
WHEN NOT EXISTS (
    SELECT 1 FROM Players
    WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE
)
BEGIN
    SELECT RAISE(ABORT, 'player does not belong to this team');
END;
```

**Explicit Indexes (5):**
1. `ix_audit_log_created`: `CREATE INDEX ix_audit_log_created ON audit_log(created);`
2. `ix_change_log_seq`: `CREATE INDEX ix_change_log_seq ON change_log(seq);`
3. `ix_sessions_user`: `CREATE INDEX ix_sessions_user ON sessions(userID);`
4. `uq_one_active_manager_per_team`: `CREATE UNIQUE INDEX uq_one_active_manager_per_team ON users(teamName) WHERE role = 'manager' AND status = 'active';`
5. `uq_one_open_invite_per_team`: `CREATE UNIQUE INDEX uq_one_open_invite_per_team ON invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL;`
**Evidence:** `sqlite_master` query in `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** All legacy series status triggers were dropped in Migration 13.

### Q12
**Answer:** Current max value in `schema_version` is **14**.
List of all migrations defined in `migrations.py`:
- `v1`: Rebuilds `users` table with 3-role CHECK constraint (`fan`, `manager`, `admin`), active/revoked check, and team binding.
- `v2`: Creates `sessions` table with cryptographic `tokenHash`, expiry timestamp, and user foreign key.
- `v3`: Creates `invitations` table with single-use `tokenHash`, expiry, and team binding.
- `v4`: Creates `app_settings` key-value table for dynamic site branding and metadata.
- `v5`: Adds `portraitPath` to `Players` and `flagPath` to `Team`.
- `v6`: Rebuilds `SquadSubmission` with state machine (`pending`, `draft`, `final`) and locks.
- `v7`: Implements `notifications` table (subsequently dropped in v14).
- `v8`: Creates `change_log` sequence table for real-time polling and outbox synchronization.
- `v9`: Creates `audit_log` table for administrative security tracking.
- `v10`: Standardizes legacy series status values to canonical lowercase (`upcoming`, `running`, `finished`).
- `v11`: Applies database security triggers (`trg_squad_player_in_team`, `trg_squad_not_locked`) and partial unique indexes (`uq_one_active_manager_per_team`, `uq_one_open_invite_per_team`).
- `v12`: Drops obsolete legacy counter columns (`matchesPlayed`, `runsScored`, `wicketsTaken`) from `Players`.
- `v13`: Permanently drops `status`, `format`, and `season` columns from `Series` and removes all status triggers.
- `v14`: Permanently drops `notifications` table and cleans stale `notifications` entity records from `change_log`.
**Evidence:** `migrations.py:28-385` and `schema_version` query.
**Status:** VERIFIED
**Notes:** All 14 migrations execute idempotently.

### Q13
**Answer:** Complete column list of `Series`:
1. `seriesID` (`INTEGER`, Primary Key, Autoincrement)
2. `seriesName` (`TEXT`, Not Null)
3. `seriesType` (`TEXT`, Not Null)
4. `teamsCount` (`INTEGER`, Not Null, Default 2)
- Do columns for dates, format, season, status or deadline exist? **NO.** They were permanently dropped from the database in Migration 13.
- Does any active code, template or JS read or write them? **NO.** All references in `app.py`, `series.js`, and `series.html` were decommissioned and removed.
**Evidence:** `PRAGMA table_info(Series)` returns exactly 4 columns; `series.js` has zero references to status filters or formats.
**Status:** VERIFIED
**Notes:** Series management is simplified to Name, Type, and participating teams.

### Q14
**Answer:** Complete column list of `Team`:
1. `teamName` (`TEXT`, Primary Key)
2. `country` (`TEXT`, Not Null)
3. `headCoach` (`TEXT`)
4. `managerName` (`TEXT`)
5. `teamType` (`TEXT`, Default 'National')
6. `teamLogo` (`TEXT`)
7. `countryLogo` (`TEXT`)
8. `flagPath` (`TEXT`)
- Win/loss, matches played, ranking, or record columns: **DO NOT EXIST** in `Team` or anywhere in `cricket_stats.db`.
- Does any UI show win/loss or record data? **NO.** `teams.html` and `teams.js` display team crest, country, team type badge ("National Team"), and head coach name. No win/loss record exists in code.
**Evidence:** `PRAGMA table_info(Team)` and inspection of `teams.html:75-115` and `teams.js:90-140`.
**Status:** VERIFIED
**Notes:** None.

### Q15
**Answer:** Complete column list of `Players`:
1. `playerID` (`TEXT`, Primary Key)
2. `playerName` (`TEXT`, Not Null)
3. `playerDOB` (`TEXT`, Not Null)
4. `playerNationality` (`TEXT`, Not Null)
5. `playerRole` (`TEXT`)
6. `teamName` (`TEXT`, Foreign Key -> `Team(teamName)` ON DELETE SET NULL)
7. `playerPic` (`TEXT`)
8. `battingStyle` (`TEXT`)
9. `bowlingStyle` (`TEXT`)
10. `battingOrder` (`TEXT`, Default 'Middle Order')
11. `battingPosition` (`TEXT`)
12. `portraitPath` (`TEXT`)
- Source of displayed career statistics (runs, wickets, batting average, strike rate, bowling average, economy, ICC ranking):
  **NONE.** These statistics DO NOT EXIST in the system. Migration 12 permanently dropped `matchesPlayed`, `runsScored`, `wicketsTaken` from the database. Neither `players.js`, `roster.js`, nor `players.html` render runs, wickets, averages, or ICC rankings. Player modal `#playerCardModal` displays biographical and stylistic attributes only (DOB, nationality, batting style, bowling style, batting position, and registered team).
**Evidence:** `PRAGMA table_info(Players)`, `players.js:609-740` (`detailedPlayerCard`), `migrations.py:346-358`.
**Status:** VERIFIED
**Notes:** Any document claiming ICC rankings or career runs is referencing obsolete or unbuilt concepts.

### Q16
**Answer:** Distinct values stored in `Players.playerRole` with row counts:
- `'Bowler'`: 95
- `'AllRounder'`: 68
- `'Batsman'`: 58
- `'WicketKeeper'`: 29 (stored in CamelCase, exactly `WicketKeeper`)
- Exact string used for the wicketkeeper role:
  - Database: `'WicketKeeper'`
  - Backend validation (`app.py`): Does NOT compare against a specific wicketkeeper role string; backend checks total squad count (`len(ids) >= 11` on final submit).
  - Frontend validation (`series.js`): Uses regex / substring normalization: `r.includes('keep') || r.includes('wk')`, mapping it internally to `'WicketKeeper'` or checking `cntWk < 1`. On submit, checks `if (!hasKeeper) { toast('Squad must include at least one wicket-keeper', 'error'); return; }`.
  - UI Labels: Displays as `'Wicket-keepers'` (View Squad modal), `'Wicket-Keeper'` (Roster badge & Select modal), and `'Keepers'` (compact mix strip).
**Evidence:** SQL query `SELECT playerRole, COUNT(*) FROM Players GROUP BY playerRole` in `scratch/gather_sec2.py`; `series.js:695`, `4445`, `4666`, `5239`, `5495`.
**Status:** VERIFIED
**Notes:** Normalization handles case and punctuation differences smoothly.

### Q17
**Answer:** Distinct values currently stored in the database:
- `Players.battingOrder`: `['Middle Order', 'Top Order', 'Lower Order', 'Tailender']`
- `Players.battingStyle`: `['Right-hand bat', 'Left-hand bat']`
- `Players.bowlingStyle`: `['Right-arm fast', 'Right-arm offbreak', 'Left-arm orthodox', 'Right-arm medium', 'Left-arm fast', 'Legbreak', 'Slow left-arm orthodox', 'Right-arm legbreak', 'Left-arm wrist spin', 'Right-arm fast-medium', 'Left-arm fast-medium']`
- `Series.seriesType`: `['Bilateral', 'Tournament']`
**Evidence:** Query execution on `cricket_stats.db` in `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** None.

### Q18
**Answer:** List of all 11 registered teams and player counts:
1. `Afghanistan Cricket Team` | Country: `Afghanistan` | Coach: `Jonathan Trott` | Manager: `None` | Type: `National` | Players: `24`
2. `Australian Cricket Team` | Country: `Australia` | Coach: `Andrew McDonald` | Manager: `None` | Type: `National` | Players: `25`
3. `Bangladesh Cricket Team` | Country: `Bangladesh` | Coach: `Chandika Hathurusingha` | Manager: `None` | Type: `National` | Players: `24`
4. `England Cricket Team` | Country: `England` | Coach: `Brendon McCullum` | Manager: `None` | Type: `National` | Players: `25`
5. `Indian Cricket Team` | Country: `India` | Coach: `Gautam Gambhir` | Manager: `None` | Type: `National` | Players: `25`
6. `New Zealand Cricket Team` | Country: `New Zealand` | Coach: `Gary Stead` | Manager: `None` | Type: `National` | Players: `24`
7. `Pakistan Cricket Team` | Country: `Pakistan` | Coach: `Mike Hesson` | Manager: `None` | Type: `National` | Players: `25`
8. `South Africa` (Automated test artifact) | Country: `South Africa` | Coach: `None` | Manager: `None` | Type: `National` | Players: `0`
9. `South Africa Cricket Team` | Country: `South Africa` | Coach: `Rob Walter` | Manager: `None` | Type: `National` | Players: `25`
10. `Sri Lanka Cricket Team` | Country: `Sri Lanka` | Coach: `Chris Silverwood` | Manager: `None` | Type: `National` | Players: `25`
11. `West Indies Cricket Team` | Country: `West Indies` | Coach: `Daren Sammy` | Manager: `None` | Type: `National` | Players: `28`
**Evidence:** Query execution on `cricket_stats.db` joining `Team` and `Players` in `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** Total roster players across all national teams = 250.

### Q19
**Answer:**
**Users:**
1. ID `1` | Fullname: `System Administrator` | Email: `admin@cricket.com` | Role: `admin` | Team: `None` | Status: `active`
2. ID `2` | Fullname: `Pakistan Manager` | Email: `manager@pakistan.com` | Role: `manager` | Team: `Pakistan Cricket Team` | Status: `active`
3. ID `3` | Fullname: `India Manager` | Email: `manager@india.com` | Role: `manager` | Team: `Indian Cricket Team` | Status: `active`
4. ID `192` | Fullname: `SA Manager` | Email: `mgr@sa.com` | Role: `manager` | Team: `South Africa` | Status: `active`

**Active Series & Squad Submission Statuses (Sample of current active tournaments):**
- Series ID `176`: `Asia Champions Trophy 2026` (`Bilateral`, 2 teams):
  - `Indian Cricket Team`: `pending`
  - `Pakistan Cricket Team`: `final` (Finalized at `2026-10-26 16:52:00`)
- Series ID `177`: `Trophy Section 8` (`Bilateral`, 2 teams):
  - `Indian Cricket Team`: `pending`
  - `Pakistan Cricket Team`: `pending`
- Series ID `178`: `Log Series` (`Tournament`, 2 teams):
  - `Indian Cricket Team`: `pending`
  - `Pakistan Cricket Team`: `draft`
- Series ID `179`: `SA Test Tour` (`Bilateral`, 2 teams):
  - `South Africa`: `final`
**Evidence:** Query on `users`, `Series`, `SquadSubmission` in `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** Passwords and hashes are strictly excluded.

### Q20
**Answer:** Foreign Key ON DELETE rules:
- `Players.teamName` -> `REFERENCES Team(teamName) ON DELETE SET NULL`
- `SeriesSquadPlayers.seriesID` -> `REFERENCES Series(seriesID) ON DELETE CASCADE`
- `SeriesSquadPlayers.teamName` -> `REFERENCES Team(teamName) ON DELETE CASCADE`
- `SeriesSquadPlayers.playerID` -> `REFERENCES Players(playerID) ON DELETE CASCADE`
- `SeriesTeams.seriesID` -> `REFERENCES Series(seriesID) ON DELETE CASCADE`
- `SeriesTeams.teamName` -> `REFERENCES Team(teamName) ON DELETE CASCADE`
- `SquadSubmission.seriesID` -> `REFERENCES Series(seriesID) ON DELETE CASCADE`
- `SquadSubmission.teamName` -> `REFERENCES Team(teamName) ON DELETE CASCADE`
- `sessions.userID` -> `REFERENCES users(id) ON DELETE CASCADE`
- `invitations.teamName` -> `REFERENCES Team(teamName) ON DELETE CASCADE`
- `audit_log.userID` -> `INTEGER` (NO foreign key constraint; audit records are never deleted by cascades).

**Deletion Traces:**
- **(a) Admin deletes a team that has players, a manager, and an open invitation:**
  - `app.py:delete_team()` executes in `write_txn()`.
  - Open invitations for that team are deleted (`DELETE FROM invitations WHERE teamName = ?`).
  - Active manager assigned to the team is cleaned: `conn.execute("UPDATE users SET teamName = NULL WHERE teamName = ?", (name,))`.
  - When `DELETE FROM Team WHERE teamName = ?` runs:
    - Players' `teamName` is automatically updated to `NULL` via `ON DELETE SET NULL`. The players are NOT deleted; they become free agents.
    - All tournament enrollments (`SeriesTeams`), submissions (`SquadSubmission`), and squad player selections (`SeriesSquadPlayers`) for that team cascade delete automatically via `ON DELETE CASCADE`.
    - Audit log entries and user accounts remain completely intact.
- **(b) Admin or Manager deletes a player who is in a series squad:**
  - `app.py:delete_player()` inspects squad status before attempting deletion:
    `SELECT 1 FROM SeriesSquadPlayers ssp JOIN SquadSubmission sub ON sub.seriesID = ssp.seriesID AND sub.teamName = ssp.teamName COLLATE NOCASE WHERE ssp.playerID = ? AND sub.status = 'final'`
  - If the player is locked in any finalized squad, deletion is aborted immediately: `raise ApiError('Player is locked in a finalized squad', 409)`.
  - If the player is only in draft or pending squads, `delete_player` removes them from `SeriesSquadPlayers` and deletes them from `Players`.
- **(c) Admin deletes a series with drafts:**
  - `app.py:delete_series()` executes `DELETE FROM Series WHERE seriesID = ?`.
  - SQLite foreign key cascade rules (`ON DELETE CASCADE`) automatically delete all corresponding rows in `SeriesTeams`, `SquadSubmission`, and `SeriesSquadPlayers`.
  - The series and all its drafts are cleanly removed in a single atomic operation without foreign key errors. Audit log records the event.
**Evidence:** `sqlite_master` DDL inspection in `scratch/gather_sec2.py` and backend logic in `app.py:643-674`, `app.py:821-842`, `app.py:1172-1188`.
**Status:** VERIFIED
**Notes:** Verified by `test_delete_manager_with_submitted_squads_succeeds` and `test_squad_validation_and_lock_guards`.

### Q21
**Answer:** Yes, both tables contain active rows:
- `change_log`: `922` rows
- `audit_log`: `1,656` rows

**Call Sites Writing to `change_log` (`record_change()`):**
1. User registration: `record_change(conn, 'users', new_id, 'created')` (`app.py:130`)
2. Avatar upload/delete: `record_change(conn, 'users', uid, 'updated')` (`app.py:237`, `246`)
3. Manager invite: `record_change(conn, 'invitations', invite_id, 'created')` (`app.py:356`)
4. Invitation revoke: `record_change(conn, 'invitations', invite_id, 'revoked')` (`app.py:372`)
5. Manager revoke: `record_change(conn, 'managers', team, 'revoked')` (`app.py:393`)
6. Manager reinstate: `record_change(conn, 'managers', team, 'reinstated')` (`app.py:410`)
7. Manager delete: `record_change(conn, 'managers', team, 'deleted')` (`app.py:431`)
8. Manager registration: `record_change(conn, 'managers', inv['teamName'], 'registered')` (`app.py:488`)
9. Team create: `record_change(conn, 'teams', team_name, 'created')` (`app.py:539`)
10. Team update: `record_change(conn, 'teams', name, 'updated')` (`app.py:586`)
11. Team delete: `record_change(conn, 'teams', name, 'deleted')` (`app.py:619`)
12. Team flag: `record_change(conn, 'teams', name, 'updated')` (`app.py:638`)
13. Player create: `record_change(conn, 'players', pid, 'created')` (`app.py:734`)
14. Player update: `record_change(conn, 'players', pid, 'updated')` (`app.py:818`)
15. Player delete: `record_change(conn, 'players', pid, 'deleted')` (`app.py:841`)
16. Player portrait: `record_change(conn, 'players', pid, 'updated')` (`app.py:860`)
17. Player reassign: `record_change(conn, 'players', pid, 'reassigned')` (`app.py:882`)
18. Squad draft/final save: `record_change(conn, 'squads', f'{series_id}:{team}', status, scope_team=None if final else team)` (`app.py:976`)
19. Series create: `record_change(conn, 'series', series_id, 'created')` (`app.py:1076`)
20. Series update: `record_change(conn, 'series', series_id, 'updated')` (`app.py:1167`)
21. Series delete: `record_change(conn, 'series', series_id, 'deleted')` (`app.py:1186`)

**Call Sites Writing to `audit_log` (`record_audit()`):**
1. User registration (`app.py:129`)
2. Login success (`app.py:157`)
3. Password change (`app.py:214`)
4. Branding settings update (`app.py:276`)
5. Branding logo upload (`app.py:304`)
6. Manager invitation issued (`app.py:355`)
7. Manager invitation revoked (`app.py:371`)
8. Manager revoked (`app.py:392`)
9. Manager reinstated (`app.py:409`)
10. Manager deleted (`app.py:430`)
11. Team deleted (`app.py:618`)
12. Player deleted (`app.py:843`)
13. Player reassigned (`app.py:883`)
14. Series created (`app.py:1075`)
15. Series updated (`app.py:1166`)
16. Series deleted (`app.py:1185`)

**Actions writing to neither:** Read operations (all `GET` routes), session logout (`POST /api/logout` only calls `revoke_session`), and contact form submission (`POST /api/contact` only writes to `contact_messages`).
**Evidence:** Exact line grep and row count output in `scratch/gather_sec2.py`.
**Status:** VERIFIED
**Notes:** None.

### Q22
**Answer:**
- Tables existing in DB but never used by running code:
  - `Squad`: contains 10 rows from an old prototype. Only read by `GET /api/squads`, which has zero callers in the frontend.
- Columns existing in DB but never used by running code:
  - `SeriesSquadPlayers.isCaptain` and `isViceCaptain`: exist with default 0, but no frontend UI or API allows setting or toggling them.
- Tables/columns used by code but missing from DB:
  - **NONE.** All tables and columns referenced in `app.py`, `rbac.py`, and `migrations.py` exist in `cricket_stats.db`. The test suite confirms 100% schema alignment with zero `OperationalError: no such column` or `no such table` failures.
**Evidence:** Grep of all SQL queries in `app.py` compared against `PRAGMA table_info` for all tables.
**Status:** VERIFIED
**Notes:** None.

---
""")

print("Part 1 written successfully.")
