# PART 2: Architecture and Technology

## 2.1 Three-Tier Architecture Specification

The system is engineered as a clean, decoupled **Three-Tier Architecture** without server-side HTML rendering engines (No Jinja2 templates).

```mermaid
flowchart TD
    subgraph ClientTier["Tier 1: Client Presentation Tier (Browser)"]
        UI["Static HTML5 Pages (11 Pages)\napp.css (24,389 lines) + navbar.css"]
        JS["Vanilla ES6+ JavaScript Modules\n(navbar.js, shell.js, auth.js, series.js, etc.)"]
        Storage["Browser localStorage\n(cricketToken, cricketUser)"]
        UI <--> JS
        JS <--> Storage
    end

    subgraph ServerTier["Tier 2: Application / API Tier (Flask Server)"]
        Router["Flask Routing & Static File Dispatcher\n(send_from_directory)"]
        RBAC["RBAC Security Engine (rbac.py)\n(@access, Bearer Token Validation, Throttling)"]
        Handlers["Domain Route Handlers (app.py)\n(Auth, Teams, Players, Series, Squads, Settings)"]
        Media["Media Pipeline (media.py)\n(Pillow validation, 3MB limit, EXIF strip, UUID)"]
        Txn["Transaction Manager (write_txn)\n(BEGIN IMMEDIATE, commit / rollback)"]
        Router --> RBAC --> Handlers
        Handlers --> Media
        Handlers --> Txn
    end

    subgraph DataTier["Tier 3: Persistence Tier (SQLite Database)"]
        DB[(cricket_stats.db\nSQLite 3.50.4 in WAL Mode)]
        Tables["15 Application Tables\n(Players, Team, Series, SquadSubmission, users, etc.)"]
        Triggers["Database Triggers\n(trg_squad_player_in_team, trg_squad_not_locked)"]
        Indexes["5 Named Performance & Unique Indexes\n(uq_one_active_manager_per_team, etc.)"]
        DB --- Tables
        DB --- Triggers
        DB --- Indexes
    end

    JS -- "HTTP JSON REST Calls (Bearer Token)" --> Router
    Txn -- "Parameterized SQL (sqlite3)" --> DB
```

### 1. Presentation Tier (Client)
- **Zero Jinja2 Templating:** The server never renders HTML dynamically on the backend. All 11 HTML pages are served verbatim as static assets via Flask's `send_from_directory()`.
- **Dynamic DOM Rendering:** Browser JavaScript modules asynchronously query JSON REST endpoints using the native `window.fetch()` API and dynamically mutate the DOM.
- **Client Storage:** Authentication state is persisted in `localStorage` under keys `cricketToken` (bearer token string) and `cricketUser` (JSON-serialized user object containing `id`, `email`, `fullname`, `role`, `teamName`, `status`, `avatarPath`).
- **Styling Architecture:** Single monolithic stylesheet `app.css` (24,389 lines) defining custom properties (CSS variables), modern CSS Grid, Flexbox, responsive layouts, role badges, and zero-scroll modal viewports.

### 2. Application Tier (Middleware & Services)
- **Framework:** Flask 3.1.2 running on Python 3.14.2.
- **Microservices Structure:**
  - `app.py`: Dispatches 18 static/page routes and 52 JSON REST routes.
  - `rbac.py`: Decorator-based role authorization (`@access`), URL-safe cryptographic token generation, PBKDF2:SHA256 password hashing, rate limiting, and SQL query scoping.
  - `media.py`: Image upload validation, EXIF sanitization, LANCZOS resizing, and storage path mapping.
  - `migrations.py`: Schema version tracking (`schema_version`) and idempotent DDL migration runner.
- **Concurrency & Transactions:** Custom context manager `write_txn()` executes `BEGIN IMMEDIATE` on SQLite connections to serialize write operations and prevent race conditions.

### 3. Data Tier (Database Engine)
- **Database Engine:** SQLite 3.50.4 embedded relational engine.
- **Storage File:** `cricket_stats.db` stored in workspace root.
- **Journal Mode:** Write-Ahead Logging (`PRAGMA journal_mode = WAL`) allowing concurrent readers while a write transaction is active.
- **Constraint Enforcement:** `PRAGMA foreign_keys = ON` enforced on every database connection.
- **Active Triggers:** Two database triggers on `SeriesSquadPlayers` enforcing squad contract integrity and permanent lock immutability.

---

## 2.2 Request-Response Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Browser
    participant Shell as shell.js / Page JS
    participant Flask as Flask Router (app.py)
    participant RBAC as Access Decorator (rbac.py)
    participant Txn as write_txn Context
    participant SQLite as SQLite WAL (cricket_stats.db)

    User->>Shell: Clicks "Submit Squad"
    Shell->>Shell: Client Validation (min 11, max 25, >=1 keeper)
    Shell->>Flask: POST /api/series/67/squad/own/submit<br/>Headers: Authorization: Bearer <token><br/>Body: {"playerIDs": [...]}
    Flask->>RBAC: Intercept request via @access('manager')
    RBAC->>SQLite: SELECT * FROM sessions WHERE tokenHash = ?
    SQLite-->>RBAC: Return session & user record
    RBAC->>RBAC: Check expiration & role == 'manager'
    RBAC->>Flask: Inject g.user into request context
    Flask->>Txn: Open write_txn() (BEGIN IMMEDIATE)
    Txn->>SQLite: SELECT status FROM SquadSubmission WHERE seriesID=67 AND teamName=?
    SQLite-->>Txn: Return status ('draft')
    Txn->>SQLite: DELETE FROM SeriesSquadPlayers WHERE seriesID=67 AND teamName=?
    Txn->>SQLite: INSERT INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (...)
    Note over SQLite: Database trigger trg_squad_player_in_team fires<br/>Database trigger trg_squad_not_locked fires
    Txn->>SQLite: INSERT OR REPLACE INTO SquadSubmission (..., status='final', finalizedAt=now)
    Txn->>SQLite: INSERT INTO audit_log VALUES (...)
    Txn->>SQLite: INSERT INTO change_log VALUES (...)
    Txn-->>Flask: Transaction COMMIT
    Flask-->>Shell: HTTP 200 OK {"success": true, "status": "final", "playerCount": 15}
    Shell-->>User: Render "Squad Finalized (Locked)" badge & disabled UI
```

---

## 2.3 Module Dependency Graph

```mermaid
graph TD
    subgraph CoreBackend["Backend Python Modules"]
        APP["app.py\n(Main Web Application & Route Catalog)"]
        RBAC["rbac.py\n(RBAC Security, Hashing, Sessions, Throttling)"]
        MIGR["migrations.py\n(Schema Migrations v1 to v14)"]
        MEDIA["media.py\n(Pillow Image Pipeline & Sanitizer)"]
        DB[("cricket_stats.db\n(SQLite 3.50.4)")]

        APP -->|imports auth & scoping| RBAC
        APP -->|imports image processing| MEDIA
        APP -->|executes on startup| MIGR
        APP -->|reads & writes| DB
        RBAC -->|queries sessions & users| DB
        MIGR -->|applies DDL & triggers| DB
    end

    subgraph FrontendClients["Frontend Client Scripts"]
        NAV["navbar.js\n(Shared Navigation)"]
        SHELL["shell.js\n(Session Guard & Toasts)"]
        AUTH["auth.js\n(Login Controller)"]
        SIGNUP["signup.js\n(Fan Signup Controller)"]
        TEAMS_JS["teams.js\n(Teams Catalogue Client)"]
        ROSTER_JS["roster.js\n(Team Roster Client)"]
        PLAYERS_JS["players.js\n(Player Catalogue Client)"]
        SERIES_JS["series.js\n(Series & Squad Client)"]

        HTML_PAGES["11 Static HTML Pages\n(index, landing, login, signup, teams, roster, players, series, admin, profile, register-manager)"]
        HTML_PAGES --> NAV
        HTML_PAGES --> SHELL
        HTML_PAGES --> TEAMS_JS
        HTML_PAGES --> ROSTER_JS
        HTML_PAGES --> PLAYERS_JS
        HTML_PAGES --> SERIES_JS
    end

    FrontendClients -- "Fetch API (JSON REST)" --> APP
```

---

## 2.4 Technology Stack with Exact Runtime Versions & Rationale

| Layer | Component | Version | Role in System | Why Chosen (Engineering Rationale) |
|---|---|---|---|---|
| **Language** | Python | `3.14.2` | Core backend runtime engine | `Why (evidence)`: Modern Python release with robust standard library (`secrets`, `sqlite3`, `hashlib`, `uuid`).<br>`Why (inferred)`: Cross-platform compatibility, clean syntax, native SQLite binding without heavy ORM overhead. |
| **Framework** | Flask | `3.1.2` | Microservice HTTP routing & static asset server | `Why (evidence)`: Micro-framework with zero boilerplate; serves static HTML and JSON APIs with minimal latency.<br>`Why (inferred)`: Avoids complex configuration overhead of Django; provides complete control over request lifecycle. |
| **Security / WSGI** | Werkzeug | `3.1.4` | Password hashing & HTTP primitives | `Why (evidence)`: Provides industry-standard `generate_password_hash` with `pbkdf2:sha256` (1M rounds) and timing-safe `check_password_hash`.<br>`Why (inferred)`: Eliminates vulnerability to timing attacks and rainbow tables. |
| **Database** | SQLite | `3.50.4` | Embedded relational database | `Why (evidence)`: Zero-configuration single-file database (`cricket_stats.db`) with full ACID compliance, foreign keys, and triggers.<br>`Why (inferred)`: No database server daemon required (unlike PostgreSQL or MySQL); perfect for standalone academic grading and isolated environments. |
| **Image Pipeline** | Pillow (PIL) | `13.0.0` | Image verification, sanitization, EXIF stripping | `Why (evidence)`: Validates true image byte headers (`img.verify()`), rejects SVG attack vectors, resizes to strict bounds via LANCZOS, and converts to RGB/RGBA.<br>`Why (inferred)`: Protects against image-borne malware, buffer exploits, and oversized asset storage. |
| **Testing** | pytest | `9.1.1` | Automated test suite execution | `Why (evidence)`: Test runner executing 17 unit and integration tests asserting RBAC policies, scoping, and data integrity.<br>`Why (inferred)`: Fast execution, parameterized fixtures (`client`), and clear failure diffs. |
| **UI Automation** | Playwright (Node) | `1.64.1` (Node v24.18.0) | Zero-scroll UI verification & screenshot capture | `Why (evidence)`: Headless Chromium browser automation used in `scratch/` to test modal responsiveness at 100% and 90% zoom.<br>`Why (inferred)`: Precise layout and viewport metric assertions impossible with simple unit tests. |

---

## 2.5 External Services & Offline Limitations

The system is designed to run almost entirely locally, with two specific external dependencies:
1. **Google Fonts CDN (`fonts.googleapis.com` / `fonts.gstatic.com`):**
   - Links in all HTML `<head>` tags load the **Inter** font family (weights 400, 500, 600, 700, 800).
   - *Offline Behavior:* If disconnected from the internet, the browser falls back to system sans-serif fonts (`system-ui, -apple-system, Segoe UI, Roboto, sans-serif`). Core functionality remains operational.
2. **FlagCDN (`flagcdn.com`):**
   - Fallback country flags are constructed dynamically via URLs such as `https://flagcdn.com/w80/${code}.png` in `teams.js`, `roster.js`, and `series.js`.
   - *Offline Behavior:* If internet access is unavailable, country flags fail to load unless locally uploaded via the admin flag upload route (`/api/teams/<name>/flag`).
3. **Internal Asset Independence:**
   - All team crest logos, player portraits, and default posters are stored locally under `images/` and served via Flask.

---

## 2.6 Deployment & Runtime Model

- **Process Execution:** Single-process Flask built-in development server.
- **Binding & Port:** `app.run(port=5001, debug=True)` [VERIFIED: `app.py:1531`].
  - Default host is `127.0.0.1` (localhost only; does not bind to external network `0.0.0.0`).
  - Debug mode is `True` (auto-reloader active).
- **Startup Script:** `Start_App.bat`:
  ```bat
  @echo off
  cd /d "%~dp0"
  start "" "http://127.0.0.1:5001/index.html"
  :loop
  python app.py
  echo Flask server stopped. Restarting in 2 seconds...
  timeout /t 2 >nul
  goto loop
  ```
  - Automatically changes to workspace directory, launches the user's default browser at `index.html`, runs `python app.py`, and wraps execution in a crash-restart loop.
- **No Production WSGI Daemon:** The project does not include Gunicorn, uWSGI, Nginx, or Docker configurations. It is packaged exclusively for local workstation demonstration.
