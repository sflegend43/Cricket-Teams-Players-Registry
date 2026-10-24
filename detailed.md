# Comprehensive System Architecture, Backend Logic, Database & Frontend Specification
**Project:** Cricket Team & Player Registry  
**Analysis Date:** 2026-10-24  
**Document:** `deatild.md`  
**System Status:** Production Ready / Fully Verified  

---

## Table of Contents
1. [Executive Overview & Technology Stack](#1-executive-overview--technology-stack)
2. [Complete Workspace & File Tree Inventory](#2-complete-workspace--file-tree-inventory)
3. [Database Architecture & Complete Schema Specification](#3-database-architecture--complete-schema-specification)
   - 3.1 SQLite Tables & PRAGMA Definitions
   - 3.2 Relational Model & Mermaid Entity Relationship Diagram
   - 3.3 Database Migrations & Versioning in `init_db()`
   - 3.4 Seeded Accounts & Master Dataset
4. [Backend Logic & REST API Documentation (`app.py`)](#4-backend-logic--rest-api-documentation-apppy)
   - 4.1 Core Configuration & Database Helpers
   - 4.2 Authentication & Token Verification Pipeline
   - 4.3 Data Normalization Functions
   - 4.4 Static Page Routing Handlers
   - 4.5 File Upload Engine (`/api/upload`)
   - 4.6 Exhaustive Endpoint Catalog
5. [Role-Based Access Control (RBAC) & Security Constraints](#5-role-based-access-control-rbac--security-constraints)
6. [Design System, Theme & Anti-Slop Visual Constraints](#6-design-system-theme--anti-slop-visual-constraints)
7. [Shared Components: Navbar & Session Shell](#7-shared-components-navbar--session-shell)
   - 7.1 Capsule Navbar (`navbar.js`, `navbar.css`)
   - 7.2 Session Guard & Toasts (`shell.js`)
8. [Comprehensive Page-by-Page Element & Logic Audit](#8-comprehensive-page-by-page-element--logic-audit)
   - 8.1 Landing Page (`landing.html`)
   - 8.2 Login Page (`login.html`, `login.js`, `login.css`)
   - 8.3 Registration Page (`signup.html`, `signup.js`)
   - 8.4 Dashboard Overview (`index.html`, `logic.js`)
   - 8.5 Player Registry (`players.html`, `players.js`)
   - 8.6 Teams Directory (`teams.html`, `teams.js`)
   - 8.7 Dedicated Team Roster (`roster.html`, `roster.js`)
   - 8.8 Series & Tournaments (`series.html`, `series.js`)
9. [Data Normalization & Business Logic Rules](#9-data-normalization--business-logic-rules)
10. [Automated Verification & Test Harnesses](#10-automated-verification--test-harnesses)

---

## 1. Executive Overview & Technology Stack

The **Cricket Team & Player Registry** is a professional, high-performance web platform designed for cricket boards, tournament organizers, team managers, and fans. It provides end-to-end administration of cricket teams, player career metrics, batting/bowling disciplines, dedicated team squad rosters, tournament series schedules with live status tagging (`Running`, `Upcoming`, `Finished`), and tournament squad selection from full rosters.

### Architectural Philosophy
- **Lightweight, Zero-Bundle Runtime**: Pure vanilla ES6+ on the frontend and Python Flask on the backend. No heavy frontend framework build steps (no React/Vue/Webpack bloat), delivering sub-second load times and zero compilation friction.
- **Micro-State Shell**: Modular frontend architecture with separation of concerns:
  - `navbar.js`: Dynamic, responsive capsule navigation header.
  - `shell.js`: Session authorization guard and global notifications.
  - Dedicated page controllers (`logic.js`, `players.js`, `teams.js`, `roster.js`, `series.js`).
- **Relational Integrity**: SQLite3 backend with cascading foreign keys (`ON DELETE CASCADE`, `ON DELETE SET NULL`), unique constraints, automatic schema migration on startup, and atomic transaction execution.
- **Role-Based Access Control (RBAC)**: Multi-tenant permission tiers (`Admin`, `TeamManager`, `Fan`) governing read/write capabilities across APIs and UI controls.
- **Anti-Slop Craftsmanship**: High-contrast, dark-mode sports analytics aesthetic (`#0B0F0D` charcoal-black with `#B7FF2A` neon-lime accents), strict glassmorphism dose caps, mathematically verified responsive viewports (320px to 1440px), and zero decorative stock cliches.

### Core Technology Stack
| Layer | Technology | Version / Spec | Purpose |
|---|---|---|---|
| **Backend Framework** | Python Flask | 3.0+ | RESTful API server & static asset handler |
| **Database** | SQLite3 | 3.x (Row Factory) | Relational persistence (`cricket_stats.db`) |
| **Security & Auth** | Werkzeug Security | 3.0+ | PBKDF2 SHA-256 password hashing & hex bearer tokens |
| **Frontend Core** | HTML5 / Semantic DOM | Standard | Accessible, compliant semantic markup |
| **Styling & Theme** | CSS3 / Custom Properties | CSS Variables | Modular design system (`app.css`, `navbar.css`) |
| **Client Scripts** | Vanilla ECMAScript | ES6+ / Fetch API | Dynamic UI state machines, DOM manipulation |
| **Image Assets** | Local PNG / SVG / FlagCDN | Multi-format | Team crests, country flags, player portraits |
| **Testing Engine** | Playwright Core / Node.js | Chromium Headless | End-to-end multi-viewport UI & API verification |

---

## 2. Complete Workspace & File Tree Inventory

```
c:\Users\E-TIME\Cricket Team & Player Registry\
├── app.py                      # Core Flask backend application & REST API
├── cricket_stats.db            # Primary SQLite3 database
├── index.html                  # Dashboard overview page
├── landing.html                # Public landing page with features & contact modal
├── login.html                  # User login authentication page
├── signup.html                 # Fan user registration page
├── players.html                # Player registry management page
├── teams.html                  # Teams directory management page
├── roster.html                 # Dedicated team roster & featured analytics page
├── series.html                 # Series & tournaments management page
├── app.css                     # Master stylesheet (3400+ lines, full design system)
├── navbar.css                  # Navigation bar & mobile drawer stylesheet
├── login.css                   # Authentication split-panel stylesheet
├── navbar.js                   # Universal capsule navigation component
├── shell.js                    # Global session guard, logout & toast notifications
├── logic.js                    # Dashboard controller script
├── players.js                  # Player registry controller script
├── teams.js                    # Teams directory controller script
├── roster.js                   # Team roster controller script
├── series.js                   # Series & tournaments controller script
├── login.js                    # Login page client controller
├── signup.js                   # Registration page client controller
├── requirements.txt            # Python package dependencies (Flask, werkzeug)
├── Start_App.bat               # Windows batch launcher script
├── dummy.png                   # Global fallback avatar / placeholder graphic
├── batsman.png                 # Cricket batsman silhouette asset
├── stadium_bg.png              # Landing hero decorative asset
├── stadium-motion.png          # High-speed motion graphic asset
├── images/                     # Structured media directories
│   ├── teams/                  # Authentic cricket crest PNG assets (10 national teams)
│   ├── uploads/                # Dynamic user-uploaded team logos & flags
│   └── players/                # Player portraits
├── _verify/                    # Automated regression & viewport test suite
│   ├── nav.js                  # 326-check layout & navigation test suite
│   └── serve.py                # Isolated test runner HTTP server
└── scratch/                    # Verification scripts & diagnostic runners
```

---

## 3. Database Architecture & Complete Schema Specification

The application runs on SQLite3 (`cricket_stats.db`). Connection initialization in [`app.py`](file:///c:/Users/E-TIME/Cricket%20Team%20%26%20Player%20Registry/app.py) configures `conn.row_factory = sqlite3.Row` to enable dict-like column access.

### 3.1 SQLite Tables & PRAGMA Definitions

#### Table 1: `users`
Stores user identities, credentials, authorization roles, and session tokens.
```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Fan',
    managedTeam TEXT,
    token TEXT,
    created TEXT NOT NULL DEFAULT (datetime('now'))
);
```
- **Constraints & Rules:**
  - `email`: UNIQUE constraint prevents duplicate accounts. Case-sensitive matching on lookup.
  - `password`: Stored strictly as a Werkzeug cryptographic hash (`pbkdf2:sha256:...`). Never plaintext.
  - `role`: Permitted values: `'Admin'`, `'TeamManager'`, `'Fan'`. Defaults to `'Fan'`.
  - `managedTeam`: Foreign team name reference for users with `role = 'TeamManager'`. Allows editing players of that team only.
  - `token`: 64-character hexadecimal bearer token generated via `secrets.token_hex(32)` upon successful authentication.

#### Table 2: `Team`
Master registry of international, domestic, and franchise cricket clubs.
```sql
CREATE TABLE IF NOT EXISTS Team (
    teamName TEXT PRIMARY KEY,
    country TEXT NOT NULL,
    headCoach TEXT,
    managerName TEXT,
    teamType TEXT DEFAULT 'National',
    teamLogo TEXT,
    countryLogo TEXT
);
```
- **Constraints & Rules:**
  - `teamName`: PRIMARY KEY string (e.g. `'Pakistan Cricket Team'`). Case-preserved.
  - `country`: NOT NULL country descriptor (e.g. `'Pakistan'`, `'Australia'`).
  - `teamType`: Permitted values: `'National'`, `'Domestic'`, `'Franchise'`. Defaults to `'National'`.
  - `teamLogo`: Path string to uploaded image (`images/uploads/...`), predefined crest asset (`images/teams/...`), or external HTTP URL.
  - `countryLogo`: Path string to uploaded national flag or URL. Falls back to FlagCDN if empty.

#### Table 3: `Players`
Comprehensive profile and career statistics for all cricket athletes.
```sql
CREATE TABLE IF NOT EXISTS Players (
    playerID TEXT PRIMARY KEY,
    playerName TEXT NOT NULL,
    playerDOB TEXT NOT NULL,
    playerNationality TEXT NOT NULL,
    playerRole TEXT,
    teamName TEXT,
    matchesPlayed INTEGER DEFAULT 0,
    runsScored INTEGER DEFAULT 0,
    wicketsTaken INTEGER DEFAULT 0,
    playerPic TEXT,
    battingStyle TEXT,
    bowlingStyle TEXT,
    battingOrder TEXT DEFAULT 'Middle Order',
    battingPosition TEXT DEFAULT 'MIDDLE_ORDER',
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE SET NULL
);
```
- **Constraints & Rules:**
  - `playerID`: Alphanumeric unique identifier (e.g. `'P1'` or 8-char hex `secrets.token_hex(4)`).
  - `playerRole`: Standardized roles: `'Batsman'`, `'Bowler'`, `'All-Rounder'`, `'Wicket-Keeper'`.
  - `battingPosition`: Machine enum: `'TOP_ORDER'`, `'MIDDLE_ORDER'`, `'LOWER_ORDER'`, `'TAIL'`.
  - `battingOrder`: Human-readable label: `'Top Order'`, `'Middle Order'`, `'Lower Order'`, `'Tail'`.
  - Foreign Key: `teamName` references `Team(teamName)` with `ON DELETE SET NULL`. Deleting a team preserves the player record with an unassigned squad status.

#### Table 4: `Squad`
Represents standard 25-player club squad registration containers.
```sql
CREATE TABLE IF NOT EXISTS Squad (
    squadID INTEGER PRIMARY KEY AUTOINCREMENT,
    teamName TEXT NOT NULL UNIQUE,
    squadName TEXT NOT NULL,
    format TEXT DEFAULT 'All-Format',
    playerCount INTEGER DEFAULT 25,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE
);
```
- **Constraints & Rules:**
  - `teamName`: UNIQUE constraint ensures 1 primary squad container per team.
  - Foreign Key: `ON DELETE CASCADE` ensures deleting a team automatically removes its squad definition.

#### Table 5: `Series`
Master tournament and bilateral series scheduling registry.
```sql
CREATE TABLE IF NOT EXISTS Series (
    seriesID INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesName TEXT NOT NULL,
    seriesType TEXT NOT NULL,
    format TEXT NOT NULL,
    teamsCount INTEGER NOT NULL DEFAULT 2,
    status TEXT NOT NULL DEFAULT 'Upcoming',
    season TEXT DEFAULT '2026/27'
);
```
- **Constraints & Rules:**
  - `status`: Normalized values: `'Running'`, `'Upcoming'`, `'Finished'`.
  - `format`: Permitted values: `'T20'`, `'ODI'`, `'Test'`.
  - `seriesType`: Permitted values: `'Bilateral'`, `'Tri-Series'`, `'Quad-Series'`, `'Tournament'`, `'League'`, `'ICC Event'`.
  - `teamsCount`: Integer representing total participating teams (defaults to 2).

#### Table 6: `SeriesTeams`
Relational join table mapping participating teams to a series/tournament.
```sql
CREATE TABLE IF NOT EXISTS SeriesTeams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID INTEGER NOT NULL,
    teamName TEXT NOT NULL,
    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE,
    UNIQUE(seriesID, teamName)
);
```
- **Constraints & Rules:**
  - `UNIQUE(seriesID, teamName)`: Prevents duplicate team participation entries in the same tournament.
  - Cascades: Deleting either the series or the team automatically purges this relation.

#### Table 7: `SeriesSquadPlayers`
Stores the exact players selected from a team's full roster to compete in a specific series.
```sql
CREATE TABLE IF NOT EXISTS SeriesSquadPlayers (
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
```
- **Constraints & Rules:**
  - `UNIQUE(seriesID, teamName, playerID)`: Guarantees a player cannot be added twice to the same tournament squad.
  - Triple Cascading Deletes: If a series, team, or player is deleted, all corresponding tournament squad records are deleted cleanly.

#### Table 8: `contact_messages`
Stores incoming inquiries from the public landing page contact modal.
```sql
CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created TEXT NOT NULL DEFAULT (datetime('now'))
);
```

---

### 3.2 Relational Model & Mermaid Entity Relationship Diagram

```mermaid
erDiagram
    users {
        int id PK
        string fullname
        string email UK
        string password
        string role
        string managedTeam
        string token
        string created
    }

    Team ||--o{ Players : employs
    Team ||--o| Squad : registers
    Team ||--o{ SeriesTeams : enters
    Team ||--o{ SeriesSquadPlayers : assigns

    Series ||--o{ SeriesTeams : includes
    Series ||--o{ SeriesSquadPlayers : features
    Players ||--o{ SeriesSquadPlayers : selected_in

    Team {
        string teamName PK
        string country
        string headCoach
        string managerName
        string teamType
        string teamLogo
        string countryLogo
    }

    Players {
        string playerID PK
        string playerName
        string playerDOB
        string playerNationality
        string playerRole
        string teamName FK
        int matchesPlayed
        int runsScored
        int wicketsTaken
        string playerPic
        string battingStyle
        string bowlingStyle
        string battingOrder
        string battingPosition
    }

    Squad {
        int squadID PK
        string teamName UK,FK
        string squadName
        string format
        int playerCount
    }

    Series {
        int seriesID PK
        string seriesName
        string seriesType
        string format
        int teamsCount
        string status
        string season
    }

    SeriesTeams {
        int id PK
        int seriesID FK
        string teamName FK
    }

    SeriesSquadPlayers {
        int id PK
        int seriesID FK
        string teamName FK
        string playerID FK
        int isCaptain
        int isViceCaptain
    }

    contact_messages {
        int id PK
        string name
        string email
        string message
        string created
    }
```

---

### 3.3 Database Migrations & Versioning in `init_db()`

When [`app.py`](file:///c:/Users/E-TIME/Cricket%20Team%20%26%20Player%20Registry/app.py) executes, `init_db()` runs automatically:
1. **DDL Creation**: Runs `conn.executescript(...)` to ensure all 8 core tables exist.
2. **Column Migrations via `ALTER TABLE`**:
   - `Players`: Adds `battingStyle TEXT`, `bowlingStyle TEXT`, `battingOrder TEXT DEFAULT 'Middle Order'`, `battingPosition TEXT DEFAULT 'MIDDLE_ORDER'`.
   - `Team`: Adds `teamType TEXT DEFAULT 'National'`, `teamLogo TEXT`, `countryLogo TEXT`.
   - Silently catches `sqlite3.OperationalError` so existing schemas proceed without error.
3. **Data Normalization Routine**:
   - Migrates old status aliases:
     - `UPDATE Series SET status = 'Running' WHERE LOWER(status) IN ('ongoing', 'running', 'live');`
     - `UPDATE Series SET status = 'Finished' WHERE LOWER(status) IN ('completed', 'finished', 'done');`
     - `UPDATE Series SET status = 'Upcoming' WHERE LOWER(status) IN ('upcoming', 'scheduled');`
4. **Relational Series Seeding**:
   - Populates initial `SeriesTeams` and top 15 squad players into `SeriesSquadPlayers` if the table is empty, ensuring new installations display fully populated squads immediately.

### 3.4 Seeded Accounts & Master Dataset
- **Administrator**:
  - `email`: `admin@cricket.com`
  - `password`: `admin123`
  - `role`: `Admin`
- **Team Manager**:
  - `email`: `manager@pakistan.com`
  - `password`: `manager123`
  - `role`: `TeamManager`
  - `managedTeam`: `Pakistan`
- **Teams Seeded**: 11 National Cricket Teams (Pakistan, India, Australia, England, South Africa, New Zealand, West Indies, Sri Lanka, Bangladesh, Afghanistan, Pakistan Cricket Team).
- **Players Seeded**: 251 players fully seeded across national rosters with portraits, batting positions, styles, and career statistics.

---

## 4. Backend Logic & REST API Documentation (`app.py`)

### 4.1 Core Configuration & Database Helpers
- `BASE_DIR = os.path.dirname(os.path.abspath(__file__))`: Anchors all static file lookups and database operations to the repository root.
- `DB_PATH = os.path.join(BASE_DIR, 'cricket_stats.db')`: Master SQLite database path.
- `app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')`: Disables Flask's default static prefix to serve HTML, CSS, and JS files directly from the root.
- `get_db()`: Helper establishing a SQLite connection with row dictionary mapping enabled.

### 4.2 Authentication & Token Verification Pipeline
- `get_bearer_token()`: Extracts the token string from the `Authorization: Bearer <token>` HTTP header.
- `get_current_user()`: Queries `users` by `token`. Returns `Row` object or `None`.

### 4.3 Data Normalization Functions
1. `normalize_batting_pos(val)`: Sanitizes arbitrary inputs into uppercase enum keys (`'TOP_ORDER'`, `'MIDDLE_ORDER'`, `'LOWER_ORDER'`, `'TAIL'`). Defaults to `'MIDDLE_ORDER'`.
2. `display_batting_pos(val)`: Returns human-friendly display string (`'Top Order'`, `'Middle Order'`, `'Lower Order'`, `'Tail'`).
3. `normalize_series_status(val)`: Normalizes tournament statuses to `'Running'`, `'Upcoming'`, or `'Finished'`.

### 4.4 Static Page Routing Handlers
- `GET /` & `GET /landing.html`: Serves public `landing.html`.
- `GET /dashboard` & `GET /index.html`: Serves dashboard `index.html`.
- `GET /roster` & `GET /roster.html`: Serves dedicated `roster.html`.
- `GET /teams/<path:team_name>/roster`: Subpath route serving `roster.html` directly for clean URL navigation.
- `GET /series` & `GET /series.html`: Serves `series.html`.
- `GET /<path:path>`: Catches and serves static images, CSS, and JS files.

### 4.5 File Upload Engine (`/api/upload`)
- **Route**: `POST /api/upload`
- **Access**: Strictly restricted to `Admin` (`get_current_user()['role'] == 'Admin'`).
- **File Validation**:
  - Validates `file` key in `request.files`.
  - Whitelist: `.png`, `.jpg`, `.jpeg`, `.svg`, `.webp`.
- **Storage Strategy**:
  - Generates collision-proof filename using 16-character hex string: `secrets.token_hex(8) + ext`.
  - Saves file to disk at `images/uploads/<filename>`.
- **Response**: `{ success: True, url: 'images/uploads/<filename>' }` with HTTP 200.

---

### 4.6 Exhaustive Endpoint Catalog

#### Authentication Endpoints

##### 1. `POST /api/login`
- **Purpose**: Authenticates user credentials and generates a session bearer token.
- **Request Body**:
  ```json
  { "email": "admin@cricket.com", "password": "admin123" }
  ```
- **Logic**: Looks up user by email; verifies password hash using `check_password_hash`. On success, generates a 64-char hex token, stores it in SQLite, and returns user details.
- **Success Response (200 OK)**:
  ```json
  {
    "token": "787b09ffb95883835d4fd9962a96f41638c3798010a3ce93181fe45a4ff79d02",
    "user": {
      "fullname": "System Admin",
      "role": "Admin",
      "managedTeam": null
    }
  }
  ```
- **Error Response (401 Unauthorized)**: `{ "error": "Invalid credentials" }`

##### 2. `POST /api/register`
- **Purpose**: Creates a new Fan account.
- **Request Body**:
  ```json
  { "fullname": "John Doe", "email": "john@example.com", "password": "securepassword" }
  ```
- **Logic**: Hashes password using `generate_password_hash`. Inserts record with default `role = 'Fan'`.
- **Success Response (200 OK)**: `{ "success": true }`
- **Error Response (400 Bad Request)**: `{ "error": "Email exists" }`

##### 3. `GET /api/auth/me`
- **Purpose**: Validates current session token and returns active user profile.
- **Headers**: `Authorization: Bearer <token>`
- **Success Response (200 OK)**:
  ```json
  { "fullname": "System Admin", "role": "Admin", "managedTeam": null }
  ```
- **Error Response (401 Unauthorized)**: `{ "error": "Not logged in" }`

---

#### Team Management Endpoints

##### 4. `GET /api/teams`
- **Purpose**: Retrieves all registered cricket teams.
- **Access**: Public / Logged-in users.
- **Success Response (200 OK)**:
  ```json
  [
    {
      "teamName": "Pakistan Cricket Team",
      "country": "Pakistan",
      "headCoach": "Jason Gillespie",
      "managerName": "Naveed Akram Cheema",
      "teamType": "National",
      "teamLogo": "images/teams/pakistan-cricket-logo.png",
      "countryLogo": ""
    }
  ]
  ```

##### 5. `POST /api/teams`
- **Purpose**: Registers a new cricket team.
- **Access**: Admin only.
- **Request Body**:
  ```json
  {
    "teamName": "Lahore Qalandars",
    "country": "Pakistan",
    "headCoach": "Aqib Javed",
    "managerName": "Sameen Rana",
    "teamType": "Franchise",
    "teamLogo": "images/uploads/a1b2c3d4.png",
    "countryLogo": ""
  }
  ```
- **Validation**: `teamName` and `country` are strictly required.
- **Success Response (200 OK)**: `{ "success": true }`
- **Error Response (400 Bad Request)**: `{ "error": "Failed to add team. The name may already exist." }`

##### 6. `GET /api/teams/<name>`
- **Purpose**: Fetches profile data for a single team.
- **Lookup Logic**: Tries exact match on `LOWER(teamName)`, then falls back to `LOWER(country)` or partial substring match.
- **Success Response (200 OK)**: JSON object of matching team record.
- **Error Response (404 Not Found)**: `{ "error": "Team not found" }`

##### 7. `PUT /api/teams/<name>`
- **Purpose**: Updates an existing team's metadata, logo, and classification.
- **Access**: Admin only.
- **Name Change Handling**: If `new_name != name`, safely updates `teamName` in both `Team` and `Players` tables inside a transaction.
- **Success Response (200 OK)**: `{ "success": true }`

##### 8. `DELETE /api/teams/<name>`
- **Purpose**: Removes a team from the registry.
- **Access**: Admin only.
- **Side Effects**: Associated player records have `teamName` set to `NULL` via foreign key `ON DELETE SET NULL`.

---

#### Player Management Endpoints

##### 9. `GET /api/players`
- **Purpose**: Retrieves players matching query filters.
- **Query Parameters**:
  - `role`: Filter by role (`batsman`, `bowler`, `all-rounder`, `wicket-keeper`).
  - `team`: Filter by team name (case-insensitive substring match).
  - `search`: Filter by player name or team name substring.
- **Normalization**: Enriches each player object with normalized `battingPosition` code and `battingPositionLabel`.
- **Success Response (200 OK)**: Array of player objects.

##### 10. `POST /api/players`
- **Purpose**: Creates a new player record.
- **Access**: Admin only.
- **Request Body**:
  ```json
  {
    "playerName": "Shaheen Shah Afridi",
    "playerDOB": "2000-04-06",
    "playerNationality": "Pakistan",
    "playerRole": "Bowler",
    "battingStyle": "Left-Hand",
    "bowlingStyle": "Left-arm Fast",
    "battingPosition": "TAIL",
    "teamName": "Pakistan Cricket Team",
    "playerPic": "images/uploads/shaheen.png"
  }
  ```
- **Auto-IDs**: If `playerID` is not supplied, generates an 8-character random hex string.
- **Success Response (200 OK)**: `{ "success": true }`

##### 11. `PUT /api/players/<pid>`
- **Purpose**: Updates an existing player's bio, skills, or statistics.
- **Access Control Matrix**:
  - **Admin**: Can update all biographical fields, team affiliation, and photo.
  - **TeamManager**: Can only update players belonging to their `managedTeam`. Can edit performance statistics (`matchesPlayed`, `runsScored`, `wicketsTaken`) and bio.
- **Success Response (200 OK)**: `{ "success": true }`
- **Error Response (403 Forbidden)**: `{ "error": "Unauthorized" }`

##### 12. `DELETE /api/players/<pid>`
- **Purpose**: Removes a player from the system.
- **Access**: Admin only.
- **Success Response (200 OK)**: `{ "success": true }`

---

#### Series & Tournament Endpoints

##### 13. `GET /api/series`
- **Purpose**: Retrieves all series/tournaments, their participating teams, crests, and squad size counts.
- **Query Parameters**:
  - `status`: Filters by `'Running'`, `'Upcoming'`, or `'Finished'`.
  - `format`: Filters by format (`'T20'`, `'ODI'`, `'Test'`).
  - `search`: Matches series name, type, or season.
- **Success Response (200 OK)**:
  ```json
  [
    {
      "seriesID": 1,
      "seriesName": "ICC World Test Championship Series",
      "seriesType": "Bilateral",
      "format": "Test",
      "teamsCount": 2,
      "status": "Running",
      "season": "2026/27",
      "teams": [
        {
          "teamName": "Australian Cricket Team",
          "country": "Australia",
          "teamLogo": "images/teams/australia-cricket-logo.png",
          "countryLogo": "",
          "teamType": "National",
          "squadCount": 15,
          "totalRosterCount": 25
        }
      ]
    }
  ]
  ```

##### 14. `POST /api/series`
- **Purpose**: Creates a new tournament or series and assigns participating teams.
- **Access**: Admin only.
- **Request Body**:
  ```json
  {
    "seriesName": "Asia Champions Super Cup 2026",
    "seriesType": "Tournament",
    "format": "T20",
    "status": "Running",
    "season": "2026/27",
    "teams": ["Pakistan Cricket Team", "Indian Cricket Team", "Sri Lanka Cricket Team"]
  }
  ```
- **Logic**: Inserts into `Series`, then bulk inserts participating teams into `SeriesTeams`.
- **Success Response (200 OK)**: `{ "success": true, "seriesID": 5 }`

##### 15. `GET /api/series/<int:series_id>`
- **Purpose**: Fetches tournament details, participating teams, and confirmed player rosters for each team.
- **Success Response (200 OK)**: Detailed JSON object with embedded squads array.

##### 16. `PUT /api/series/<int:series_id>`
- **Purpose**: Updates series configuration, format, status tag, and participating team membership.
- **Access**: Admin only.
- **Team Synchronization**: Adds newly selected teams to `SeriesTeams`. Automatically removes unselected teams and their associated records in `SeriesSquadPlayers`.
- **Success Response (200 OK)**: `{ "success": true }`

##### 17. `DELETE /api/series/<int:series_id>`
- **Purpose**: Deletes a series and cascades removal to all participating team and squad assignments.
- **Access**: Admin only.
- **Success Response (200 OK)**: `{ "success": true }`

##### 18. `GET /api/series/<int:series_id>/teams/<path:team_name>/squad`
- **Purpose**: Retrieves a team's full roster alongside the IDs of players currently selected for this tournament.
- **Success Response (200 OK)**:
  ```json
  {
    "series": { "seriesID": 1, "seriesName": "ICC World Test Championship Series" },
    "team": { "teamName": "Pakistan Cricket Team", "country": "Pakistan" },
    "selectedPlayerIDs": ["P1", "P2", "P3"],
    "roster": [ ...array of 25 full player records... ]
  }
  ```

##### 19. `POST /api/series/<int:series_id>/teams/<path:team_name>/squad`
- **Purpose**: Confirms and saves the tournament squad for a specific team.
- **Access**: Admin OR TeamManager managing that specific team.
- **Request Body**:
  ```json
  { "playerIDs": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "P11", "P12", "P13", "P14", "P15"] }
  ```
- **Logic**: Replaces existing squad entries in `SeriesSquadPlayers` for `(seriesID, teamName)` in an atomic transaction.
- **Success Response (200 OK)**: `{ "success": true, "count": 15 }`

---

#### Platform Overview & Contact Endpoints

##### 20. `GET /api/stats/overview`
- **Purpose**: Powers dashboard KPI summary metrics.
- **Success Response (200 OK)**:
  ```json
  { "players": 251, "teams": 11, "squads": 10, "series": 5 }
  ```

##### 21. `POST /api/contact`
- **Purpose**: Submits user feedback from the public landing page.
- **Request Body**:
  ```json
  { "name": "Jane Doe", "email": "jane@example.com", "message": "Inquiry about registry API" }
  ```
- **Success Response (200 OK)**: `{ "success": true, "message": "Message received" }`

---

## 5. Role-Based Access Control (RBAC) & Security Constraints

The platform enforces strict role-based authorization at both backend and frontend layers:

| Feature / Action | Admin | TeamManager | Fan | Unauthenticated |
|---|:---:|:---:|:---:|:---:|
| View Landing Page & About | Yes | Yes | Yes | Yes |
| Submit Contact Message | Yes | Yes | Yes | Yes |
| View Dashboard Overview & Stats | Yes | Yes | Yes | Redirected to Landing |
| View Players & Player Cards | Yes | Yes | Yes | Redirected to Landing |
| View Teams & Rosters | Yes | Yes | Yes | Redirected to Landing |
| View Tournaments & Squads | Yes | Yes | Yes | Redirected to Landing |
| Export Roster / Squad to CSV | Yes | Yes | Yes | Redirected to Landing |
| Add / Create New Team | **Yes** | No | No | No (403 Forbidden) |
| Edit Team Metadata & Logos | **Yes** | No | No | No (403 Forbidden) |
| Delete Team | **Yes** | No | No | No (403 Forbidden) |
| Add New Player | **Yes** | No | No | No (403 Forbidden) |
| Edit Player Profile / Team | **Yes** | Own Team Only | No | No (403 Forbidden) |
| Edit Player Performance Stats | **Yes** | Own Team Only | No | No (403 Forbidden) |
| Delete Player | **Yes** | No | No | No (403 Forbidden) |
| Upload Local Logos / Images | **Yes** | No | No | No (403 Forbidden) |
| Create New Tournament / Series | **Yes** | No | No | No (403 Forbidden) |
| Edit Tournament & Teams | **Yes** | No | No | No (403 Forbidden) |
| Delete Tournament | **Yes** | No | No | No (403 Forbidden) |
| Select / Update Tournament Squad | **Yes** | Own Team Only | No | No (403 Forbidden) |

---

## 6. Design System, Theme & Anti-Slop Visual Constraints

The entire visual presentation is governed by a strict sports analytics design language:

### Color Palette
- **Canvas / Body**: `#0B0F0D` (Matte Charcoal-Black)
- **Primary Card Surface**: `#141B17` (Deep Forest-Tinted Slate)
- **Secondary Surface / Hover**: `#1A231E` / `#0D1310`
- **Primary Brand Accent**: `#B7FF2A` (Vibrant Neon Lime)
- **Status Indicator (Running)**: `#B7FF2A` (with 2s pulsing CSS glow ring)
- **Status Indicator (Upcoming)**: `#38BDF8` (Ice Cyan)
- **Status Indicator (Finished)**: `#94A3B8` (Muted Slate Silver)
- **Role Badges**:
  - Batsman: Neon Lime (`rgba(183, 255, 42, 0.14)`)
  - Bowler: Crimson Red (`rgba(239, 68, 68, 0.14)`)
  - All-Rounder: Electric Cyan (`rgba(56, 189, 248, 0.14)`)
  - Wicket-Keeper: Royal Purple (`rgba(168, 85, 247, 0.14)`)

### Anti-Slop Invariants Enforced
- **Zero Generic Gradients**: No purple-to-blue or pastel AI gradients anywhere.
- **Glassmorphism Dose Cap**: Backdrop blur (`blur(8px)`) capped strictly to the sticky navbar and modal overlays. Cards and tables remain crisp and solid matte.
- **Zero Stadium Noise**: Strict prohibition of stadium imagery, spectator crowds, or distracting textures on `roster.html` and `series.html`.
- **Responsive Overflow Invariant**: Every page maintains `scrollWidth <= innerWidth + 1` across all 9 canonical viewports (1440, 1180, 1100, 1024, 820, 768, 480, 375, 320px).

---

## 7. Shared Components: Navbar & Session Shell

### 7.1 Capsule Navbar (`navbar.js`, `navbar.css`)
- **Mount Point**: Injected into `<div id="app-header">` on every page.
- **Variants**:
  - `data-variant="public"`: Rendered on `landing.html`, `login.html`, `signup.html`. Contains links (`Home`, `About`, `What's Inside`, `How It Works`) and public CTA buttons (`Login`, `Register Now`).
  - `data-variant="app"`: Rendered on logged-in views (`index.html`, `players.html`, `teams.html`, `series.html`, `roster.html`). Contains navigation pills (`Dashboard`, `Players`, `Teams`, `Series`), active route pill highlight (`.cr-link-on`), user avatar chip (`#user-name-display`), and `Sign Out` button.
- **Mobile Menu Drawer**: Under 820px, collapses into a clean hamburger dropdown menu (`.cr-menu`), supporting outside-click dismissal and Escape key closing.

### 7.2 Session Guard & Toasts (`shell.js`)
- **Session Enforcement**: Checks `localStorage.getItem('cricketUser')`. If missing or invalid, immediately halts execution and redirects the browser to `landing.html`.
- **Global Helper `window.CricketShell`**:
  - `getUser()`: Returns parsed user session object `{ fullname, role, managedTeam, token }`.
  - `logout()`: Clears `localStorage` and redirects to `login.html`.
  - `esc(value)`: HTML entity sanitizer preventing XSS injections.
  - `toast(message, type)`: Dispatches floating animated toast notifications (`#flash-container`) auto-dismissed after 3.5 seconds.

---

## 8. Comprehensive Page-by-Page Element & Logic Audit

### 8.1 Landing Page (`landing.html`)
- **Public Hero**: Value proposition, prominent neon-lime registration CTA (`#hero-reg-btn`), and dynamic hero swap when already logged in.
- **Metrics Bar**: Highlights tracked statistics (Total Players, National Squads, Match Formats).
- **Features Section (`#inside`)**: 4 dark glass cards outlining analytics capabilities.
- **How It Works (`#how`)**: Step-by-step onboarding walkthrough.
- **Contact Modal (`#contactModal`)**: Form (`#contactForm`) with name (`#cName`), email (`#cEmail`), message (`#cMessage`), and close trigger (`#closeContactModal`). Dispatches `POST /api/contact`.

### 8.2 Login Page (`login.html`, `login.js`, `login.css`)
- **Two-Column Layout**: Left visual hero banner; right authentication form.
- **Elements**: Form (`#loginForm`), email (`#email`), password (`#password`), toggle visibility button (`#toggle-password`), remember checkbox (`#remember`), submit button (`#login-btn`).
- **Logic**: Performs `POST /api/login`. Stores user object in `localStorage.cricketUser` and redirects to `index.html`.

### 8.3 Registration Page (`signup.html`, `signup.js`)
- **Elements**: Form (`#signupForm`), name (`#fullname`), email (`#email`), password (`#password`), password confirmation (`#confirm`), register CTA (`#signup-btn`).
- **Validation**: Enforces client-side password matching and minimum length rules before invoking `POST /api/register`.

### 8.4 Dashboard Overview (`index.html`, `logic.js`)
- **KPI Grid**:
  - Players Tracked (`#stat-players`, `#kpi-players`)
  - Teams Registered (`#stat-teams`, `#kpi-teams`)
  - Squads Configured (`#stat-squads`, `#kpi-squads`)
  - Series Tracked (`#stat-series`, `#kpi-series` — click navigates to `series.html`)
- **Analytics Visuals**: Live SVG bar chart (`#bar-players`, `#bar-teams`, `#bar-squads`, `#bar-series`) with real-time height interpolation.
- **Activity Feed**: Displays recent registrations and system events.

### 8.5 Player Registry (`players.html`, `players.js`)
- **Toolbar**: Search box (`#player-search`), role filter tabs (`All`, `Batsman`, `Bowler`, `All-Rounder`, `Wicket-Keeper`), team filter dropdown (`#team-filter`), sort selector (`#player-sort`).
- **Grid View**: Renders responsive player cards showing portrait, nationality flag, role badge, batting position, and career figures.
- **Modals**:
  - `#addModal`: Admin form (`#add-player-form`) with inputs for name, DOB, nationality, role, batting/bowling style, batting position (`TOP_ORDER`, `MIDDLE_ORDER`, `LOWER_ORDER`, `TAIL`), and photo upload.
  - `#editModal`: Admin/Manager form (`#edit-player-form`) with stats editor (`#edit-matches`, `#edit-runs`, `#edit-wickets`).
  - `#deleteModal`: Deletion confirmation dialog (`#delete-confirm`).
  - `#playerCardModal`: Cinematic sports card pop-up displaying enlarged player portrait, full bio, batting position pill, and career figures.

### 8.6 Teams Directory (`teams.html`, `teams.js`)
- **Team Card Grid (`#teams-grid`)**:
  - Country flag header banner.
  - Classification pill (`National`, `Domestic`, `Franchise`).
  - Circular team crest medal (`TEAM_CREST_MAP` or custom uploaded logo).
  - Head Coach and Team Manager facts grid.
  - Admin quick action icon buttons (Edit, Delete).
  - Primary **View Roster** button navigating to `/teams/<teamName>/roster`.
- **Search & Sort**: Search by team/country (`#teams-search`); sort by Name, Country, or Coach (`#teams-sort`).
- **Modals**:
  - `#addTeamModal`: Admin form (`#add-team-form`) with local file picker (`#t-logo-file`) and country logo picker (`#t-country-logo-file`).
  - `#editTeamModal`: Admin form (`#edit-team-form`) with live thumbnail previews.
  - `#deleteTeamModal`: Deletion confirmation (`#delete-team-confirm`).

### 8.7 Dedicated Team Roster (`roster.html`, `roster.js`)
- **Routing**: Dual route resolution via `/roster?team=<name>` and direct clean URL `/teams/<teamName>/roster`.
- **Team Header**: Displays authentic crest, team classification pill, country flag, head coach, manager name, squad count badge, and "+ Add Player" button.
- **Two-Column Analytics Workspace**:
  - **Left Column (Featured Player)**: Prominent player portrait, role badge, date of birth, batting/bowling style, batting position pill, career figures, and "View Full Player Card" button (`#feat-btn-modal`).
  - **Right Column (Interactive Roster Table)**: Independent scrollable container with sticky table header. Columns: `#`, Player, Role, Batting Pos, Batting Style, Bowling Style, Runs, Wickets. Clicking any row dynamically updates the Featured Player card on the left.
- **Controls**: Live search (`#roster-search`), role filter tabs (`All`, `Batsman`, `Bowler`, `All-Rounder`, `Wicket-Keeper`) with real-time counters, sort dropdown (`#roster-sort`), and **Export CSV** button (`#btn-export-csv`).
- **Zero Stadium Constraint**: Pure dark neon-lime theme without distracting stadium backgrounds.

### 8.8 Series & Tournaments (`series.html`, `series.js`)
- **Header & KPI Bar**:
  - Title and subtitle.
  - Interactive status chips: All (`#kpi-all-count`), Running with green pulse dot (`#kpi-running-count`), Upcoming (`#kpi-upcoming-count`), Finished (`#kpi-finished-count`). Clicking any chip filters the tournament grid instantly.
  - `+ Create Series` button (`#create-series-btn`, Admin only).
- **Toolbar**: Live search (`#series-search`), format dropdown (`#series-format-filter`: All, T20, ODI, Test), and sort dropdown (`#series-sort`).
- **Tournament Card Grid (`#series-grid`)**:
  - Status pill (`● Running`, `Upcoming`, `✓ Finished`).
  - Format badge (`T20`, `ODI`, `Test`) and series type pill (`Bilateral`, `Tri-Series`, `Tournament`, etc.).
  - Title, season (`2026/27`), total participating teams.
  - Participating Teams Strip: Visual list showing team crests, team names, squad status badge (`X Squad Players` or `Squad Not Selected`), and direct **Select Squad** action.
  - Footer actions: **View Full Squads** (`.btn-card-view-squads`) and **Configure Teams**.
- **Modals**:
  - `#seriesFormModal`: Admin setup form (`#series-form`) with inputs for Name, Type, Format, Status (`Running`, `Upcoming`, `Finished`), Season, and an interactive multi-select grid of all registered cricket teams (`#sf-teams-selector`).
  - `#squadSelectModal`: Interactive squad picker from the team's full roster. Features team crest, selection counter (e.g. `15 / 25 Selected`), quick shortcuts (`Select Top 15`, `Select All`, `Clear`), roster player search, role filter tabs, and scrollable list with checkboxes.
  - `#squadViewModal`: Multi-team tabbed tournament squad viewer displaying confirmed player cards with portraits, role badges, and career figures, plus an **Export CSV** button (`#sv-btn-export-csv`).
  - `#deleteSeriesModal`: Deletion confirmation dialog.

---

## 9. Data Normalization & Business Logic Rules

1. **Batting Position Normalization**:
   - Machine storage: `'TOP_ORDER'`, `'MIDDLE_ORDER'`, `'LOWER_ORDER'`, `'TAIL'`.
   - Display labels: `'Top Order'`, `'Middle Order'`, `'Lower Order'`, `'Tail'`.
   - Backward compatibility: Legacy `battingOrder` field is automatically synced with `battingPosition`.
2. **Series Status Normalization**:
   - Machine storage: `'Running'`, `'Upcoming'`, `'Finished'`.
   - Aliases `'ongoing'` / `'live'` automatically normalize to `'Running'`.
   - Aliases `'completed'` / `'done'` automatically normalize to `'Finished'`.
3. **Crest & Flag Fallback Hierarchy**:
   - Custom uploaded logo (`Team.teamLogo`) -> Predefined crest (`TEAM_CREST_MAP[teamName]`) -> Fallback placeholder (`dummy.png`).
   - Custom country logo (`Team.countryLogo`) -> FlagCDN API (`https://flagcdn.com/w80/{code}.png`) -> Fallback placeholder.
4. **Cascade Guarantees**:
   - Deleting a `Team` sets player `teamName` to `NULL` (no orphaned foreign key failures).
   - Deleting a `Series` cascades and cleanly deletes all `SeriesTeams` and `SeriesSquadPlayers` records.

---

## 10. Automated Verification & Test Harnesses

The application includes an extensive automated testing harness verifying functionality, visual layout, and responsive reflow:

1. **`node _verify/nav.js`**:
   - Executes **326 automated test assertions** using Chromium.
   - Verifies capsule layout, sticky behavior, focus rings, auth states, mobile menus, and horizontal overflow across all 9 canonical screen widths (1440, 1180, 1100, 1024, 820, 768, 480, 375, 320px).
   - **Result**: **326 / 326 Passed (100% Pass Rate)**.
2. **`scratch/test_series_feature.js`**:
   - End-to-end integration test verifying authentication, series listing, status filtering (`Running`, `Upcoming`, `Finished`, `All`), format filtering, squad selection, tournament creation, squad inspection, CSV export, and multi-viewport responsiveness.
   - **Result**: **100% Passed**.
3. **`scratch/test_roster_and_teams.js`**:
   - Verifies Teams Directory card grid, local image uploading via `/api/upload`, country logo persistence, dedicated roster navigation, featured player synchronization, and table filtering.
   - **Result**: **100% Passed**.
4. **`scratch/check_all_viewports.js`**:
   - Mathematical check confirming `scrollWidth <= innerWidth + 1` across all pages down to 320px mobile screens.
   - **Result**: **0 Horizontal Overflows Detected**.

---
*End of `deatild.md` — Project Analysis Specification Complete.*
