# scratch/build_master_complete_detail.py
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def strip_em_dashes(text: str) -> str:
    # Rule R-02: FORBIDDEN em dash character in any text
    return text.replace('\u2014', ' - ').replace('—', ' - ')

# Load verification sources
with open(os.path.join(BASE_DIR, 'verification', '2', 'verified_fact_sheet.md'), 'r', encoding='utf-8') as f:
    fact_sheet = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'verification', '1', 'ANSWERS.md'), 'r', encoding='utf-8') as f:
    answers_r1 = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'verification', '2', 'ANSWERS_ROUND2.md'), 'r', encoding='utf-8') as f:
    answers_r2 = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'complete-detail.md'), 'r', encoding='utf-8') as f:
    cd = f.read()

# 1. Update Header & Schema version
cd = cd.replace("**Schema Version:** 13 (Latest Migrations Applied)", "**Schema Version:** 14 (Latest Migrations Applied)")
cd = cd.replace("all 13 primary tables", "all 15 application tables")
cd = cd.replace("Versions 1 through 13", "Versions 1 through 14")
cd = cd.replace("17 Pytest integration tests (16 passed, 1 skipped)", "17 Pytest integration tests (16 passed, 1 skipped, runtime 24.28s)")

# 2. Update Master Index to include Parts IX, X, XI
old_idx_end = "- [30. Architectural Evolution & Decommissioning Log](#30-architectural-evolution--decommissioning-log)"
new_idx_end = """- [30. Architectural Evolution & Decommissioning Log](#30-architectural-evolution--decommissioning-log)
- [PART IX: VERIFIED FACT SHEET & ARCHITECTURAL BASELINE REFERENCE](#part-ix-verified-fact-sheet--architectural-baseline-reference)
  - [31. Executive Verification Summary & Errata Reconciliation](#31-executive-verification-summary--errata-reconciliation)
  - [32. System Facts & Real Code Architecture](#32-system-facts--real-code-architecture)
  - [33. Relational Database Reality (Schema v14)](#33-relational-database-reality-schema-v14)
  - [34. Authentication, Session & Security Reality](#34-authentication-session--security-reality)
  - [35. Role-Based Permissions Reality](#35-role-based-permissions-reality)
  - [36. Squad Engine & Regulatory Reality](#36-squad-engine--regulatory-reality)
  - [37. Real UI Screens vs. 14 SRS Wireframes](#37-real-ui-screens-vs-14-srs-wireframes)
  - [38. Automated Test Suite Reality](#38-automated-test-suite-reality)
  - [39. Definitive SRS Statement Reconciliation](#39-definitive-srs-statement-reconciliation)
- [PART X: COMPREHENSIVE VERIFICATION QUESTIONNAIRE & EVIDENCE-BACKED ANSWERS (ROUND 1: Q1 TO Q94)](#part-x-comprehensive-verification-questionnaire--evidence-backed-answers-round-1-q1-to-q94)
  - [40. Section 1: Project and Technology (Q1 - Q7)](#40-section-1-project-and-technology-q1---q7)
  - [41. Section 2: Database Specifications & Queries (Q8 - Q22)](#41-section-2-database-specifications--queries-q8---q22)
  - [42. Section 3: Authentication, Sessions & Security (Q23 - Q34)](#42-section-3-authentication-sessions--security-q23---q34)
  - [43. Section 4: Roles & Permissions Governance (Q35 - Q40)](#43-section-4-roles--permissions-governance-q35---q40)
  - [44. Section 5: Squad Drafting Engine (Q41 - Q49)](#44-section-5-squad-drafting-engine-q41---q49)
  - [45. Section 6: Administrative Features (Q50 - Q55)](#45-section-6-administrative-features-q50---q55)
  - [46. Section 7: Pages, Elements & Viewport States (Q56 - Q68)](#46-section-7-pages-elements--viewport-states-q56---q68)
  - [47. Section 8: REST API Directory (Q69 - Q73)](#47-section-8-rest-api-directory-q69---q73)
  - [48. Section 9: Automated Verification Tests (Q74 - Q78)](#48-section-9-automated-verification-tests-q74---q78)
  - [49. Section 10: Claim Verification & Refutations (Q79 - Q90)](#49-section-10-claim-verification--refutations-q79---q90)
  - [50. Section 11: Final Audits & Edge Cases (Q91 - Q94)](#50-section-11-final-audits--edge-cases-q91---q94)
- [PART XI: FOLLOW-UP VERIFICATION & INCONSISTENCY RESOLUTIONS (ROUND 2: C1 TO C18)](#part-xi-follow-up-verification--inconsistency-resolutions-round-2-c1-to-c18)
  - [51. Resolution of Contradictions C1 to C18](#51-resolution-of-contradictions-c1-to-c18)
  - [52. Corrected Q69 API Directory Specification](#52-corrected-q69-api-directory-specification)
  - [53. Final Verification Coverage & Sign-Off](#53-final-verification-coverage--sign-off)"""
cd = cd.replace(old_idx_end, new_idx_end)

# 3. Update Abstract (4.1)
old_abstract = """### 4.1 Abstract
The **Cricket Team & Player Registry System** is an enterprise-grade full-stack web application developed using **Python (Flask)** and **SQLite 3** to automate and govern team administration, player statistical indexing, and tournament squad selections. The system supports three user roles: **Administrators**, **Team Managers**, and **Fans**. Fans can freely browse international teams, view positional rosters, search players with live filtering, review career metrics in interactive modals, and inspect series squads with role-composition analytics. Team Managers authenticate securely to draft, validate, and finalize tournament squads under strict regulatory constraints (11–25 players, mandatory wicketkeeper). Administrators govern system users, issue cryptographic manager invitations, and schedule tournaments. Backed by an ACID-compliant relational SQLite database in WAL mode with automated schema migrations, the platform guarantees high-speed read concurrency, strict referential integrity, and comprehensive auditability."""

new_abstract = """### 4.1 Abstract
The **Cricket Team & Player Registry System** is an enterprise-grade full-stack web application developed using **Python 3.14 (Flask 3.1)** and **SQLite 3.50** to automate and govern team administration, player registry management, and tournament squad selections. The system strictly governs three authenticated user roles: **Administrators**, **Team Managers**, and **Fans**. Public visitors (Guests) have access to the public landing page, contact submission, login, fan signup, and manager token registration; all application registry data pages require an active, authenticated bearer session (enforced on the client via `shell.js` and on the backend via `@access`). Authenticated Fans browse national teams, positional rosters, and series squads, search players with live client-side filtering, and inspect biographical and playing-style disciplines in interactive modals (career aggregate totals, runs, wickets, averages, and ICC rankings are not stored). Team Managers authenticate securely to draft, validate, and finalize tournament squads under regulatory constraints (11 to 25 players and mandatory wicketkeeper guided and enforced in the browser; 11 to 30 players validated on the backend). Finalized squads are permanently locked against post-submission mutation. Administrators govern manager onboarding via single-use cryptographic invitation tokens (3-day expiry), configure platform branding, and perform team, player, and series CRUD directly on their dedicated interface views. Backed by an ACID-compliant relational SQLite database (schema version 14, 15 application tables) in WAL mode with automated schema migrations, the platform guarantees high-speed read concurrency, strict referential integrity, and comprehensive auditability."""
cd = cd.replace(old_abstract, new_abstract)

# 4. Update Introduction (4.2)
old_intro = """### 4.2 Introduction
Traditional cricket administration relies on fragmented spreadsheets and manual communication, resulting in data conflicts, duplicate player entries, illegal squad sizes, and delayed public dissemination. The Cricket Team & Player Registry System eliminates these inefficiencies via three unified modules:
- **Fan / Public Module:** Unrestricted access to teams, rosters, player search, statistics modals, and finalized tournament squads with visual role-balance metrics.
- **Team Manager Module:** Authenticated access allowing managers to draft players for active series from their national pool, save progress as drafts, and submit locked squads prior to deadlines.
- **Admin Governance Module:** Full administrative authority to onboard managers via single-use invitation tokens, manage teams and players, schedule series, and track submission progress."""

new_intro = """### 4.2 Introduction
Traditional cricket administration relies on fragmented spreadsheets and manual communication, resulting in data conflicts, duplicate player entries, illegal squad sizes, and delayed public dissemination. The Cricket Team & Player Registry System eliminates these inefficiencies via three unified modules:
- **Public & Fan Module:** Provides public landing, contact form, login, fan self-registration, and manager invitation onboarding. Once authenticated, Fans access teams, rosters, player search, biographical and playing-style modals, and finalized tournament squads with visual role-balance metrics.
- **Team Manager Module:** Authenticated access allowing managers to manage player profiles for their assigned team, draft series squads from their national pool, save progress as drafts (0 to 30 players), and submit immutable locked squads (11 to 25 players with at least one wicketkeeper enforced in the browser).
- **Admin Governance Module:** Full administrative authority to onboard managers via single-use cryptographic invitation tokens (3-day validity), configure global branding (site name and logo), manage tournaments/series, and perform team and player CRUD on their dedicated pages."""
cd = cd.replace(old_intro, new_intro)

# 5. Update Objectives (4.5)
old_obj = """### 4.5 Objectives
- **User-Friendly Interface:** Responsive dark-mode interface functioning without horizontal clipping or modal scrollbars across standard desktop and laptop viewports (tested at 100% and 90% zoom).
- **Automated Player & Team Registry:** Authoritative database cataloging player career disciplines, batting/bowling statistics, ICC rankings, and national team profiles.
- **Role-Based Access Control (RBAC):** Cryptographically enforced permission tiers distinguishing Admin, Team Manager, Fan, and Guest.
- **Regulatory Squad Drafting Engine:** Automated enforcement of squad selection rules (11–25 player capacity, minimum 1 wicketkeeper, national player ownership).
- **Squad Submission & Lockout Governance:** Atomic draft saving and permanent submission locking that prevents post-deadline modifications.
- **Cryptographic Manager Invitation System:** Secure onboarding requiring single-use administrative tokens linked to verified official emails.
- **Database Integrity & Auditability:** Relational SQLite schema with Write-Ahead Logging (WAL), foreign keys, automated migration versioning, and change logging."""

new_obj = """### 4.5 Objectives
- **User-Friendly Interface:** Responsive dark-mode interface functioning without horizontal clipping or modal scrollbars across standard desktop and laptop viewports (verified at 100% and 90% browser zoom with zero overflow).
- **Automated Player & Team Registry:** Authoritative database cataloging player identity, nationality, role, batting style, bowling style, batting order, batting position, and national team affiliation. Career aggregate metrics (runs, wickets, averages) and ICC rankings are intentionally not stored.
- **Role-Based Access Control (RBAC):** Cryptographically enforced permission tiers distinguishing Admin, Team Manager, Fan, and Guest, with deny-by-default routing and token session management.
- **Regulatory Squad Drafting Engine:** Automated enforcement of squad selection rules (11 to 25 player capacity and minimum 1 wicketkeeper enforced in the interface; 11 to 30 players validated on the backend; strict national team player ownership enforced by database triggers).
- **Squad Submission & Lockout Governance:** Atomic draft saving and permanent submission locking that prevents post-submission modifications (state-driven lockout with no deadline engine and no administrative unlock path).
- **Cryptographic Manager Invitation System:** Secure onboarding requiring single-use administrative tokens (3-day expiration) linked to assigned national teams and official email addresses.
- **Database Integrity & Auditability:** Relational SQLite schema (schema version 14, 15 application tables) with Write-Ahead Logging (WAL), foreign keys, automated migration versioning, and persistent change/audit logging."""
cd = cd.replace(old_obj, new_obj)

# 6. Update Tools & Tech (4.7)
old_tools = """### 4.7 Tools and Technology
- **Backend Runtime:** Python 3.10+ / Flask 3.x WSGI server.
- **Database Architecture:** SQLite 3 in Write-Ahead Logging (`WAL`) mode with foreign key enforcement and automated migration engine (`migrations.py`).
- **Frontend Stack:** Semantic HTML5, CSS3 Custom Properties (CSS variables), modern ES6+ JavaScript. Zero-build vanilla architecture (no Webpack or Babel required).
- **Testing & Verification:** `pytest` (API unit/integration tests), `Playwright` / Chromium (Automated headless zoom and viewport tests), Visual Studio Code, Mermaid.js."""

new_tools = """### 4.7 Tools and Technology
- **Backend Runtime:** Python 3.14.2 / Flask 3.1.2 WSGI server with Werkzeug 3.1.4, Pillow 13.0.0, running on port 5001.
- **Database Architecture:** SQLite 3.50.4 in Write-Ahead Logging (`WAL`) mode with foreign key enforcement (`PRAGMA foreign_keys = ON`), schema version 14, and automated migration engine (`migrations.py`).
- **Frontend Stack:** Semantic HTML5 (11 core pages), CSS3 Custom Properties (4 CSS files, `app.css` design system with 24,389 lines), modern vanilla ES6+ JavaScript (14 JS files). Zero external JS runtime dependencies; external resources strictly limited to Google Fonts (Inter, Cabinet Grotesk) and FlagCDN fallback images.
- **Testing & Verification:** `pytest` 9.1.1 (17 automated RBAC and integrity tests: 16 passed, 1 skipped in 24.28s), `Playwright` 1.64.1 (Node.js Chromium headless browser verification for zero-scroll modal layouts at 100% and 90% zoom)."""
cd = cd.replace(old_tools, new_tools)

# 7. Update System Design Flowchart (4.8)
old_flowchart = """```mermaid
flowchart TD
    Guest([Visitor / Fan]) --> Landing[Landing Page]
    Landing --> TeamsView[Teams Directory]
    Landing --> PlayersView[Player Registry]
    Landing --> SeriesView[Tournaments & Series]
    TeamsView --> RosterView[Team Roster Page]
    PlayersView --> PlayerModal[Player Profile Modal]
    SeriesView --> ViewSquadModal[View Squad Modal with Squad Mix]

    Manager([Team Manager]) --> ManagerAuth[Login / Token Register]
    ManagerAuth --> ManagerSeries[Series Page with Manager Controls]
    ManagerSeries --> SelectSquadModal[Select Squad Modal]
    SelectSquadModal -- "Select 11-25 Players + Keeper" --> ValidateRules{Valid Squad?}
    ValidateRules -- "Pass" --> SubmitSquad[Submit & Lock Squad]
    ValidateRules -- "Fail" --> RealtimeWarning[Display Warning / Disable Submit]

    Admin([System Administrator]) --> AdminAuth[Admin Login]
    AdminAuth --> AdminConsole[Admin Console Dashboard]
    AdminConsole --> InviteManager[Generate Manager Tokens]
    AdminConsole --> SeriesConfig[Create Series & Assign Teams]
    AdminConsole --> TeamsPlayersCRUD[Manage Teams & Players]
```"""

new_flowchart = """```mermaid
flowchart TD
    Guest([Public Visitor / Guest]) --> Landing[Landing Page / Contact Modal]
    Guest --> AuthGateway{Authenticate?}
    AuthGateway -- "Fan Signup" --> SignupPage[signup.html -> login.html]
    AuthGateway -- "Token Invite" --> MgrReg[register-manager.html]
    AuthGateway -- "Login" --> LoginPage[login.html]
    LoginPage --> Dashboard[index.html Authenticated Dashboard]
    
    Dashboard --> TeamsView[Teams Directory teams.html]
    Dashboard --> PlayersView[Player Registry players.html]
    Dashboard --> SeriesView[Tournaments & Series series.html]
    TeamsView --> RosterView[Team Roster Page roster.html]
    PlayersView --> PlayerModal[Player Detail Modal #playerCardModal]
    SeriesView --> ViewSquadModal[View Squad Modal #squadViewModal]

    Manager([Team Manager]) --> Dashboard
    SeriesView -- "Own Enrolled Team" --> SelectSquadModal[Select Squad Modal #squadSelectModal]
    SelectSquadModal -- "Pick 11-25 Players + Keeper" --> ValidateRules{Browser & DB Guards}
    ValidateRules -- "Valid" --> SubmitSquad[Submit & Lock Squad - Permanent]
    ValidateRules -- "Invalid" --> RealtimeWarning[Display Toast / Disable Submit]

    Admin([System Administrator]) --> Dashboard
    Dashboard --> AdminConsole[Admin Console admin.html]
    AdminConsole --> InviteManager[Manager Invites Tab]
    AdminConsole --> BrandingSettings[Platform Branding Tab]
    TeamsView -- "Admin Role" --> TeamCRUD[Add/Edit/Delete Team Modals]
    PlayersView -- "Admin Role" --> PlayerCRUD[Add/Edit/Delete Player Modals]
    SeriesView -- "Admin Role" --> SeriesCRUD[Create/Edit/Delete Series Modals]
```"""
cd = cd.replace(old_flowchart, new_flowchart)

# 8. Update NFR-02 Session Token & NFR-04
cd = cd.replace("64-character unguessable hex strings generated via `secrets.token_hex(32)`", "43-character URL-safe strings generated via `secrets.token_urlsafe(32)` (stored as SHA-256 hashes in `sessions.tokenHash`)")
cd = cd.replace("5 MB limit", "3 MB limit")
cd = cd.replace("0.0.0.0", "127.0.0.1")

# 9. Update Wireframe 8 Player Modal Table 11
old_table11 = """| **T1** | Player Headshot & Name Banner | Displays official headshot | Confirms player identity | Header Hero |
| **T2** | Batting Career Metrics | Inspects Runs, Avg, Strike Rate| Analyzes batting suitability | Top Stat Grid |
| **T3** | Bowling Career Metrics | Inspects Wickets, Economy, Avg | Analyzes bowling suitability | Mid Stat Grid |
| **T4** | ICC Ranking Badge & Role Tag | Checks international ranking | Confirms positional role | Header Right |
| **T5** | Discipline & Nationality Badges| Verifies eligibility | Confirms registration validity | Body Tags |
| **T6** | Close Action Control | Dismisses modal overlay | Returns to registry browsing | Modal Top-Right |"""

new_table11 = """| **T1** | Player Headshot & Name Banner | Displays official headshot | Confirms player identity | Header Hero |
| **T2** | Biographical Attributes | Date of Birth, Nationality | Confirms biographical eligibility | Top Info Grid |
| **T3** | Playing Disciplines | Batting Style, Bowling Style | Analyzes playing suitability | Technical Grid |
| **T4** | Positional Placement | Batting Order, Batting Position | Tactical placement in team lineup | Placement Grid |
| **T5** | Official Team & Role Tag | Assigned Team, Positional Role | Confirms positional role & team | Header Right |
| **T6** | Close Action Control | Dismisses modal overlay | Returns to registry browsing | Modal Top-Right |"""
cd = cd.replace(old_table11, new_table11)

# 10. Update Wireframe 11 View Squad Modal Table 14
old_table14 = """| **T1** | National Flag & Team Banner | Identifies squad nationality | Confirms team inspection | Modal Hero |
| **T2** | Squad Strength Header Card | Evaluates overall squad rating | Evaluates team rating | Metric Box |
| **T3** | 4-Color Segmented Mix Bar | Visualizes squad distribution | Analyzes tactical balance | Progress Track |
| **T4** | Positional Role Breakdown Cards| Counts Batsmen, Bowlers, etc. | Confirms regulatory compliance | 4-Grid Cards |
| **T5** | Selected Players Card Grid | Reviews 11–25 player details | Inspects individual profiles | Scrollable Grid |
| **T6** | Close Modal Action | Dismisses squad mix modal | Returns to series hub | Top-Right Close |"""

new_table14 = """| **T1** | National Flag & Team Banner | Identifies squad nationality | Confirms team inspection | Modal Hero |
| **T2** | Total Players Header Card | Displays squad player count | Confirms squad size | Metric Box |
| **T3** | 4-Color Segmented Mix Bar | Visualizes squad distribution | Analyzes tactical balance | Progress Track |
| **T4** | Positional Role Breakdown Cards| Counts Batsmen, Bowlers, etc. | Confirms regulatory compliance | 4-Grid Cards |
| **T5** | Selected Players Card/Table Grid| Reviews 11 to 25 player details | Inspects individual profiles | Scrollable Grid |
| **T6** | Close Modal Action | Dismisses squad mix modal | Returns to series hub | Top-Right Close |"""
cd = cd.replace(old_table14, new_table14)

# 11. Update Table 15 Admin Console Wireframe
old_table15 = """| **T1** | Metrics Overview KPI Cards | Total Teams, Players, Series | Assesses system scale | Dashboard Top |
| **T2** | Manager Invitation Form | Enters email & team selection | Issues cryptographic token | Form Container |
| **T3** | Pending Invitations Table | Monitors token status | Tracks onboarding pipeline | Data Table |
| **T4** | Active Managers Directory | Revoke / Reinstate actions | Governs managerial authority | Data Table |
| **T5** | System Audit Log Viewer | Tracks changes & IP origins | Enforces accountability | Log Container |"""

new_table15 = """| **T1** | Manager Coverage KPI Cards | Assigned, Unassigned, Total | Assesses manager staffing | Dashboard Top |
| **T2** | Manager Invitation Form | Enters email & team selection | Issues cryptographic token | Form Container |
| **T3** | Pending Invitations Table | Monitors token status & revoke | Tracks onboarding pipeline | Data Table |
| **T4** | Active Managers Directory | Revoke / Reinstate / Delete | Governs managerial authority | Data Table |
| **T5** | Platform Branding Tab | Site Name text, Logo upload | Updates global site branding | Tab Container |"""
cd = cd.replace(old_table15, new_table15)

# 12. Update Database Section 12 DDL to contain all 15 tables
old_ddl_marker = "## 12. Complete DDL for All 13 Relational Tables & Entities"
new_ddl = """## 12. Complete DDL for All 15 Relational Tables & Entities

The SQLite 3 database (`cricket_stats.db`) operates at Schema Version 14 with Write-Ahead Logging (`WAL`) enabled, foreign keys strictly enforced (`PRAGMA foreign_keys = ON`), and contains exactly 15 application tables plus SQLite's internal `sqlite_sequence` metadata table.

```sql
-- 1. Master Team Registry
CREATE TABLE Team (
    teamName    TEXT PRIMARY KEY,
    country     TEXT NOT NULL,
    headCoach   TEXT,
    managerName TEXT,
    teamType    TEXT DEFAULT 'National',
    teamLogo    TEXT,
    countryLogo TEXT,
    flagPath    TEXT
);

-- 2. Master Players Registry
CREATE TABLE Players (
    playerID          TEXT PRIMARY KEY,
    playerName        TEXT NOT NULL,
    playerDOB         TEXT NOT NULL,
    playerNationality TEXT NOT NULL,
    playerRole        TEXT,
    teamName          TEXT,
    playerPic         TEXT,
    battingStyle      TEXT,
    bowlingStyle      TEXT,
    battingOrder      TEXT DEFAULT 'Middle Order',
    battingPosition   TEXT,
    portraitPath      TEXT,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE SET NULL
);

-- 3. High Performance Squad Container (Dormant Phase 1 Legacy Table, 10 Rows)
CREATE TABLE Squad (
    squadID     INTEGER PRIMARY KEY AUTOINCREMENT,
    teamName    TEXT NOT NULL UNIQUE,
    squadName   TEXT NOT NULL,
    format      TEXT DEFAULT 'All-Format',
    playerCount INTEGER DEFAULT 25,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE
);

-- 4. Master Series & Tournaments Registry
CREATE TABLE Series (
    seriesID   INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesName TEXT NOT NULL,
    seriesType TEXT NOT NULL,
    teamsCount INTEGER NOT NULL DEFAULT 2
);

-- 5. Series-Team Junction Table
CREATE TABLE SeriesTeams (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID   INTEGER NOT NULL,
    teamName   TEXT NOT NULL,
    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE,
    UNIQUE(seriesID, teamName)
);

-- 6. Selected Series Squad Players
CREATE TABLE SeriesSquadPlayers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID      INTEGER NOT NULL,
    teamName      TEXT NOT NULL,
    playerID      TEXT NOT NULL,
    isCaptain     INTEGER DEFAULT 0,
    isViceCaptain INTEGER DEFAULT 0,
    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE,
    FOREIGN KEY (playerID) REFERENCES Players(playerID) ON DELETE CASCADE,
    UNIQUE(seriesID, teamName, playerID)
);

-- 7. User Accounts & Multi-Tenant RBAC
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
CREATE UNIQUE INDEX IF NOT EXISTS uq_one_active_manager_per_team
ON users(teamName) WHERE role = 'manager' AND status = 'active';

-- 8. Active Bearer Sessions
CREATE TABLE sessions (
    tokenHash TEXT PRIMARY KEY,
    userID    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created   TEXT DEFAULT (datetime('now')),
    lastSeen  TEXT DEFAULT (datetime('now')),
    expiresAt TEXT NOT NULL,
    userAgent TEXT
);
CREATE INDEX IF NOT EXISTS ix_sessions_user ON sessions(userID);

-- 9. Cryptographic Manager Invitations
CREATE TABLE invitations (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    tokenHash TEXT NOT NULL UNIQUE,
    teamName  TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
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

-- 10. Tournament Squad Submission State Machine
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

-- 11. Platform Branding & Global Settings
CREATE TABLE app_settings (
    key       TEXT PRIMARY KEY,
    value     TEXT,
    updatedBy INTEGER REFERENCES users(id),
    updated   TEXT DEFAULT (datetime('now'))
);

-- 12. Real-Time Change Sequence Log (Outbox Pipeline)
CREATE TABLE change_log (
    seq         INTEGER PRIMARY KEY AUTOINCREMENT,
    entity      TEXT NOT NULL,
    entityKey   TEXT,
    action      TEXT NOT NULL,
    scopeTeam   TEXT,
    scopeUserID INTEGER,
    created     TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS ix_change_log_seq ON change_log(seq);

-- 13. System Security & Administrative Audit Log
CREATE TABLE audit_log (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    userID  INTEGER,
    action  TEXT NOT NULL,
    target  TEXT,
    detail  TEXT,
    ip      TEXT,
    created TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS ix_audit_log_created ON audit_log(created DESC);

-- 14. Public Inquiries & Contact Messages
CREATE TABLE contact_messages (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL,
    email   TEXT NOT NULL,
    message TEXT NOT NULL,
    created TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 15. Automated Migration Tracking Version Entity
CREATE TABLE schema_version (
    version    INTEGER PRIMARY KEY,
    applied_at TEXT DEFAULT (datetime('now'))
);
```"""

# Find DDL section and replace
ddl_pattern = r"## 12\. Complete DDL for All 13 Relational Tables & Entities[\s\S]*?(?=## 13\. Database Triggers & Referential Guards)"
cd = re.sub(ddl_pattern, new_ddl + "\n\n", cd)

# 13. Update Section 14 Schema Migrations
old_mig = """## 14. Schema Migrations Engine History (Versions 1 to 13)"""
new_mig = """## 14. Schema Migrations Engine History (Versions 1 to 14)

The database evolves via an idempotent migration pipeline in `migrations.py`:
- **Version 1 (Users Table Rebuild):** Rebuilt `users` table with 3-role CHECK constraint (`fan`, `manager`, `admin`), manager-team binding, and partial unique index `uq_one_active_manager_per_team`.
- **Version 2 (Sessions Table):** Created `sessions` table storing SHA-256 token hashes, user agent, sliding `lastSeen`, and explicit `expiresAt`.
- **Version 3 (Invitations Table):** Created `invitations` table with SHA-256 token hashes, single-use constraints, and `uq_one_open_invite_per_team` partial index.
- **Version 4 (Branding Settings Table):** Created `app_settings` key-value store for site name and branding logo paths.
- **Version 5 (Image Columns):** Added `flagPath` to `Team` and `portraitPath` to `Players` for Pillow-validated media assets.
- **Version 6 (SquadSubmission Workflow):** Created `SquadSubmission` state machine table tracking `pending`, `draft`, and `final` squad progress.
- **Version 7 (Notifications Inbox):** Initially introduced `notifications` table (subsequently decommissioned in v14).
- **Version 8 (Change Log Outbox):** Created sequence-based `change_log` table for delta polling and SSE change distribution.
- **Version 9 (Audit Log):** Created `audit_log` table for immutable security auditing.
- **Version 10 (Series Normalization):** Normalized series types to `'Bilateral'`, `'Triangular'`, and `'Tournament'`.
- **Version 11 (Status Lowercase & Triggers):** Added triggers `trg_squad_player_in_team` and `trg_squad_not_locked` to enforce squad integrity at database level.
- **Version 12 (Drop Player Counters):** Removed legacy redundant statistical counters (`matchesPlayed`, `runsScored`, `wicketsTaken`) from `Players`.
- **Version 13 (Drop Series Status/Format/Season):** Removed legacy `status`, `format`, and `season` columns from `Series` table along with obsolete series status triggers.
- **Version 14 (Decommission Notifications):** Permanently dropped `notifications` table and cleaned obsolete notification change-log records in favor of direct endpoint polling via `/api/manager/squad-requests`."""

mig_pattern = r"## 14\. Schema Migrations Engine History \(Versions 1 to 13\)[\s\S]*?(?=## 15\. Master Seed Data & Initial System Accounts)"
cd = re.sub(mig_pattern, new_mig + "\n\n", cd)

# 14. Update REST API Directory Section with Full Corrected Q69 Table
old_api_pattern = r"# PART IV: EXHAUSTIVE REST API ENDPOINT DIRECTORY[\s\S]*?(?=# PART V: SERIES SQUAD DRAFTING & VIEWING ENGINE DEEP DIVE)"

new_api_section = """# PART IV: EXHAUSTIVE REST API ENDPOINT DIRECTORY (52 ENDPOINTS)

The Cricket Team & Player Registry System exposes 52 HTTP REST endpoints implemented across `app.py`. All data-access endpoints require an active Bearer session token and enforce strict Role-Based Access Control via the `@access` decorator.

### Master RESTful API Directory Table (Complete Contract Specification)

| # | Method | Path | Purpose | Auth / Role | Request Params / Body | Success Response | Error Responses | DB Tables Read/Written | Side Effects / Logs | Frontend Caller |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | POST | `/api/register` | Self-register fan account | Public | `{ fullname, email, password }` | 200 `{ success: true, message: "Account created successfully" }` | 400 (Validation), 409 (Email exists), 429 (Rate limit 5/min) | R/W: `users` | `audit_log` (`USER_REGISTER`), `change_log` | `signup.js` |
| 2 | POST | `/api/login` | Authenticate user & open session | Public | `{ email, password }` | 200 `{ token, user: { id, email, fullname, role, teamName, avatarPath } }` | 400, 401 (Invalid creds or revoked), 429 (5/min) | R: `users`, W: `sessions`, `users.lastLogin` | `audit_log` (`LOGIN_SUCCESS` / `LOGIN_FAIL`) | `login.js` |
| 3 | POST | `/api/logout` | Revoke active session token | Fan, Manager, Admin | Bearer Header | 200 `{ success: true }` | 401 (Unauthorized) | W: `sessions` (DELETE) | `audit_log` (`LOGOUT`) | `navbar.js` |
| 4 | GET | `/api/me` | Fetch authenticated profile | Fan, Manager, Admin | Bearer Header | 200 `{ id, email, fullname, role, teamName, avatarPath, created, lastLogin }` | 401 (Unauthorized) | R: `users` | None | `profile.html` (inline) |
| 5 | GET | `/api/auth/me` | Alias for `/api/me` | Fan, Manager, Admin | Bearer Header | 200 `{ ...user }` | 401 (Unauthorized) | R: `users` | None | *Internal alias* |
| 6 | PUT | `/api/me` | Update personal profile name | Fan, Manager, Admin | `{ fullname }` | 200 `{ success: true, user }` | 400 (Bad input), 401 | R/W: `users` | `audit_log` (`USER_UPDATE`), `change_log` | `profile.html` (inline) |
| 7 | PUT | `/api/me/password` | Change account password | Fan, Manager, Admin | `{ oldPassword, newPassword }` | 200 `{ success: true, message: "Password updated successfully" }` | 400, 401 (Incorrect old password) | R/W: `users.password` | `audit_log` (`PASSWORD_CHANGE`) | `profile.html` (inline) |
| 8 | POST | `/api/me/avatar` | Upload profile avatar (Base64) | Fan, Manager, Admin | `{ avatar: "data:image/..." }` | 200 `{ success: true, avatarPath }` | 400, 401, 413 (>2MB) | W: `users.avatarPath` | File written to disk, `audit_log` | `profile.html` (inline) |
| 9 | DELETE | `/api/me/avatar` | Remove custom profile avatar | Fan, Manager, Admin | Bearer Header | 200 `{ success: true }` | 401 | W: `users.avatarPath` (SET NULL) | Disk file unlinked, `audit_log` | `profile.html` (inline) |
| 10 | GET | `/api/settings` | Read site branding configuration | Public | None | 200 `{ siteName, logoPath }` | None | R: `app_settings` | None | `navbar.js`, `shell.js`, `admin.html` |
| 11 | PUT | `/api/admin/settings` | Update site branding text | Admin | `{ siteName }` | 200 `{ success: true, siteName }` | 400, 401, 403 | R/W: `app_settings` | `audit_log` (`SETTINGS_UPDATE`), `change_log` | `admin.html` (inline) |
| 12 | POST | `/api/admin/settings/logo` | Upload brand logo image | Admin | `{ logo: "data:image/..." }` | 200 `{ success: true, logoPath }` | 400, 401, 403, 413 (>2MB) | W: `app_settings` (key='logoPath') | Disk file written, `audit_log` | `admin.html` (inline) |
| 13 | GET | `/api/admin/managers` | List managers & team coverage | Admin | Bearer Header | 200 `{ managers: [...], coverage: { totalTeams, assignedTeams, unassignedTeams } }` | 401, 403 | R: `users`, `Team`, `invitations` | None | `admin.html` (inline) |
| 14 | POST | `/api/admin/managers/invite` | Create manager invitation token | Admin | `{ teamName, email }` | 201 `{ success: true, token, inviteLink, teamName, email }` | 400, 401, 403, 404 (Team not found), 409 (Active invite/mgr exists) | R/W: `invitations`, R: `Team`, `users` | `audit_log` (`INVITE_CREATE`), `change_log` | `admin.html` (inline) |
| 15 | GET | `/api/admin/invitations` | List all invitation tokens | Admin | Bearer Header | 200 `[ { id, tokenHash, teamName, email, createdAt, expiresAt, usedAt, revokedAt } ]` | 401, 403 | R: `invitations` | None | `admin.html` (inline) |
| 16 | DELETE | `/api/admin/invitations/<id>` | Revoke manager invitation | Admin | URL `<int:invite_id>` | 200 `{ success: true }` | 401, 403, 404 | W: `invitations.revokedAt` | `audit_log` (`INVITE_REVOKE`), `change_log` | `admin.html` (inline) |
| 17 | POST | `/api/admin/managers/<id>/revoke` | Revoke manager account | Admin | URL `<int:manager_id>` | 200 `{ success: true }` | 401, 403, 404 | W: `users.status` ('revoked'), `sessions` (DELETE) | `audit_log` (`MANAGER_REVOKE`), `change_log` | `admin.html` (inline) |
| 18 | POST | `/api/admin/managers/<id>/reinstate`| Reinstate manager account | Admin | URL `<int:manager_id>` | 200 `{ success: true }` | 401, 403, 404 | W: `users.status` ('active') | `audit_log` (`MANAGER_REINSTATE`), `change_log` | `admin.html` (inline) |
| 19 | DELETE | `/api/admin/managers/<id>` | Permanently delete manager | Admin | URL `<int:manager_id>` | 200 `{ success: true }` | 401, 403, 404 | W: `invitations.usedBy=NULL`, `SquadSubmission.submittedBy=NULL`, `users.createdBy=NULL`, `sessions` (DELETE), `users` (DELETE) | `audit_log` (`MANAGER_DELETE`), `change_log` | `admin.html` (inline) |
| 20 | GET | `/api/invitations/<token>` | Validate manager invite token | Public | URL `<token>` | 200 `{ valid: true, teamName, email }` | 404 (Invalid, expired, or revoked token) | R: `invitations`, `Team` | None | `register-manager.html` (inline) |
| 21 | POST | `/api/register/manager` | Complete manager onboarding | Public | `{ token, fullname, password }` | 201 `{ success: true, message: "Manager account registered successfully" }` | 400, 404 (Invalid token), 409 (Email in use) | R/W: `invitations.usedAt`, `users` | `audit_log` (`MANAGER_REGISTER`), `change_log` | `register-manager.html` (inline) |
| 22 | GET | `/api/teams` | List all cricket teams | Fan, Manager, Admin | Bearer Header | 200 `[ { teamName, country, headCoach, managerName, teamType, teamLogo, countryLogo, flagPath, playerCount } ]` | 401 (Unauthorized) | R: `Team`, `Players` | None | `teams.js`, `series.js` |
| 23 | POST | `/api/teams` | Create new team | Admin | `{ teamName, country, headCoach?, managerName?, teamType?, teamLogo?, countryLogo? }` | 201 `{ success: true, teamName }` | 400, 401, 403, 409 (Team exists) | W: `Team` | `audit_log` (`TEAM_CREATE`), `change_log` | `teams.js` |
| 24 | GET | `/api/teams/<name>` | Get team details & roster | Fan, Manager, Admin | URL `<name>` | 200 `{ teamName, country, headCoach, managerName, teamType, teamLogo, countryLogo, flagPath, players: [...] }` | 401, 404 | R: `Team`, `Players` | None | `roster.js` |
| 25 | PUT | `/api/teams/<name>` | Update team details | Admin | URL `<name>`, `{ country, headCoach?, managerName?, teamType?, teamLogo?, countryLogo? }` | 200 `{ success: true }` | 400, 401, 403, 404 | W: `Team` | `audit_log` (`TEAM_UPDATE`), `change_log` | `teams.js` |
| 26 | DELETE | `/api/teams/<name>` | Delete team (strict pre-flight checks) | Admin | URL `<name>` | 200 `{ success: true }` | 401, 403, 404, 409 (Enrolled in series, has players, manager, or invites) | W: `Team` (DELETE) | `audit_log` (`TEAM_DELETE`), `change_log` | `teams.js` |
| 27 | POST | `/api/teams/<name>/flag` | Upload team flag/banner | Admin | URL `<name>`, `{ flag: "data:image/..." }` | 200 `{ success: true, flagPath }` | 400, 401, 403, 404, 413 (>2MB) | W: `Team.flagPath`, `Team.countryLogo` | Disk file written, `audit_log` | `teams.js` |
| 28 | GET | `/api/players` | Query players with filters | Fan, Manager, Admin | Query: `team`, `role`, `search`, `page`, `limit` | 200 `{ players: [...], total, page, limit, totalPages }` | 401 (Unauthorized) | R: `Players` | None | `players.js` |
| 29 | POST | `/api/players` | Create new player record | Admin, Manager (own team) | `{ playerName, playerDOB, playerNationality, playerRole, teamName, battingStyle?, bowlingStyle?, battingPosition?, playerPic? }` | 201 `{ success: true, playerID }` | 400, 401, 403 (Manager picking other team), 409 | W: `Players` | `audit_log` (`PLAYER_CREATE`), `change_log` | `players.js`, `roster.js` |
| 30 | GET | `/api/players/<pid>` | Get single player profile | Fan, Manager, Admin | URL `<pid>` | 200 `{ playerID, playerName, playerDOB, playerNationality, playerRole, teamName, battingStyle, bowlingStyle, battingOrder, battingPosition, playerPic, portraitPath }` | 401, 404 | R: `Players` | None | `players.js`, `roster.js` |
| 31 | PUT | `/api/players/<pid>` | Update player details | Admin, Manager (own team) | URL `<pid>`, `{ playerName, playerDOB, playerNationality, playerRole, battingStyle?, bowlingStyle?, battingPosition? }` | 200 `{ success: true }` | 400, 401, 403, 404 | W: `Players` | `audit_log` (`PLAYER_UPDATE`), `change_log` | `players.js`, `roster.js` |
| 32 | DELETE | `/api/players/<pid>` | Delete player record | Admin, Manager (own team) | URL `<pid>` | 200 `{ success: true }` | 401, 403, 404, 409 (Locked in final squad) | W: `Players` (DELETE), `SeriesSquadPlayers` (DELETE) | `audit_log` (`PLAYER_DELETE`), `change_log` | `players.js`, `roster.js` |
| 33 | POST | `/api/players/<pid>/portrait`| Upload player portrait | Admin, Manager (own team) | URL `<pid>`, `{ portrait: "data:image/..." }` | 200 `{ success: true, portraitPath }` | 400, 401, 403, 404, 413 (>2MB) | W: `Players.portraitPath`, `Players.playerPic` | Disk file written, `audit_log` | `players.js`, `roster.js` |
| 34 | PUT | `/api/players/<pid>/assignment`| Transfer player to team | Admin | URL `<pid>`, `{ teamName }` | 200 `{ success: true }` | 400, 401, 403, 404 | W: `Players.teamName` | `audit_log` (`PLAYER_TRANSFER`), `change_log` | `players.js` |
| 35 | GET | `/api/series` | List all tournaments & progress | Fan, Manager, Admin | Bearer Header | 200 `[ { seriesID, seriesName, seriesType, teamsCount, teams: [ { teamName, status } ], submittedCount } ]` | 401 (Unauthorized) | R: `Series`, `SeriesTeams`, `SquadSubmission` | None | `series.js` |
| 36 | POST | `/api/series` | Create series & enroll teams | Admin | `{ seriesName, seriesType, teams: ["Team A", "Team B", ...] }` | 201 `{ success: true, seriesID }` | 400 (<2 teams), 401, 403, 409 (Name in use) | W: `Series`, `SeriesTeams`, `SquadSubmission` | `audit_log` (`SERIES_CREATE`), `change_log` | `series.js` |
| 37 | GET | `/api/series/<id>` | Get tournament details | Fan, Manager, Admin | URL `<int:series_id>` | 200 `{ seriesID, seriesName, seriesType, teamsCount, teams: [...] }` | 401, 404 | R: `Series`, `SeriesTeams`, `SquadSubmission` | None | `series.js` |
| 38 | PUT | `/api/series/<id>` | Update tournament metadata | Admin | URL `<int:series_id>`, `{ seriesName, seriesType, teams: [...] }` | 200 `{ success: true }` | 400, 401, 403, 404 | W: `Series`, `SeriesTeams`, `SquadSubmission` | `audit_log` (`SERIES_UPDATE`), `change_log` | `series.js` |
| 39 | DELETE | `/api/series/<id>` | Delete tournament | Admin | URL `<int:series_id>` | 200 `{ success: true }` | 401, 403, 404 | W: `Series`, `SeriesTeams`, `SquadSubmission`, `SeriesSquadPlayers` (DELETE) | `audit_log` (`SERIES_DELETE`), `change_log` | `series.js` |
| 40 | GET | `/api/series/<id>/squad/own` | Get manager's team squad | Manager | URL `<int:series_id>`, Bearer Header | 200 `{ status, players: [...], availablePlayers: [...], isCaptain, isViceCaptain }` | 401, 403 (Not a manager or team not in series), 404 | R: `SeriesSquadPlayers`, `SquadSubmission`, `Players` | None | `series.js` |
| 41 | PUT | `/api/series/<id>/squad/own` | Save draft squad selection | Manager | URL `<int:series_id>`, `{ playerIDs: [...], captainID?, viceCaptainID? }` | 200 `{ success: true, status: "draft" }` | 400 (>25 players in UI / >30 on server), 401, 403 (Finalized), 404 | W: `SeriesSquadPlayers`, `SquadSubmission.status='draft'` | `audit_log` (`SQUAD_DRAFT`), `change_log` | `series.js` |
| 42 | POST | `/api/series/<id>/squad/own/submit`| Submit final 11-25 player squad | Manager | URL `<int:series_id>`, `{ playerIDs: [...], captainID?, viceCaptainID? }` | 200 `{ success: true, status: "submitted" }` | 400 (<11 or >25 players, no keeper), 401, 403 | W: `SeriesSquadPlayers`, `SquadSubmission.status='final'` | `audit_log` (`SQUAD_SUBMIT`), `change_log` | `series.js` |
| 43 | GET | `/api/series/<id>/teams/<name>/squad`| Inspect participating squad | Fan, Manager, Admin | URL `<int:series_id>`, `<name>` | 200 `{ teamName, status, players: [...] }` | 401, 404 | R: `SeriesSquadPlayers`, `SquadSubmission`, `Players` | None | `series.js` |
| 44 | GET | `/api/manager/squad-requests`| Pending squad notifications | Manager | Bearer Header | 200 `[ { seriesID, seriesName, status } ]` | 401, 403 | R: `SeriesTeams`, `SquadSubmission`, `Series` | None | `series.js` |
| 45 | POST | `/api/events/ticket` | Acquire short-lived SSE ticket | Fan, Manager, Admin | Bearer Header | 200 `{ ticket: "<hex-token>" }` | 401 (Unauthorized) | W: In-memory ticket registry | None | `shell.js`, `transitions.js` |
| 46 | GET | `/api/events` | Live Server-Sent Events stream | Public (validates ticket) | Query: `?ticket=<token>` | 200 (text/event-stream) | 401 (Invalid/expired ticket) | R: `change_log` | Long-lived stream connection | `shell.js` |
| 47 | GET | `/api/changes` | Poll delta changes | Fan, Manager, Admin | Query: `?since=<seq>` | 200 `{ changes: [...], latestSeq }` | 401 | R: `change_log` | None | `shell.js` |
| 48 | GET | `/api/stats/overview` | Dashboard summary metrics | Fan, Manager, Admin | Bearer Header | 200 `{ players: 250, teams: 11, squads: 10, series: 125 }` | 401 | R: `Players`, `Team`, `Series` | None | `index.html` (inline) |
| 49 | GET | `/api/squads` | Query Phase 1 national squads | Fan, Manager, Admin | Bearer Header | 200 `[ { squadID, teamName, seriesName, season, squadType, playerCount, dateCreated } ]` | 401 | R: `Squad` | None | *API Directory* |
| 50 | POST | `/api/contact` | Submit contact inquiry | Public | `{ name, email, message }` | 200 `{ success: true, message: "Thank you for contacting us." }` | 400 (Validation), 429 (5/min) | W: `contact_messages` | `audit_log` (`CONTACT_SUBMIT`) | `landing.html` |
| 51 | POST | `/api/seed` | Reset & re-seed test data | Admin | Bearer Header | 200 `{ success: true, message: "Database reseeded" }` | 401, 403 | W: All database tables | `audit_log` (`DB_SEED`) | *Admin dev tool* |
| 52 | POST | `/api/dev/reset` | Truncate test artifacts | Admin | Bearer Header | 200 `{ success: true, message: "Dev reset completed" }` | 401, 403 | W: Database tables | `audit_log` (`DEV_RESET`) | *Admin dev tool* |
"""

cd = re.sub(old_api_pattern, new_api_section + "\n\n", cd)

# 15. Update Section 24 Squad Mix Role Colors
old_colors = """- **Role Colors:** `#b7ff2a` (Batsmen), `#38bdf8` (Bowlers), `#fbbf24` (All-Rounders), `#fb7185` (Wicketkeepers)."""
new_colors = """- **Role Colors:** Wicketkeeper `#b4ff2c`, Batsman `#6fd3ff`, All-Rounder `#ffb84d`, Bowler `#ff8fa3` (as defined in `series.js`). Bowlers receive the rounding remainder so that total percentages sum to exactly 100%."""
cd = cd.replace(old_colors, new_colors)

# 16. Append PART IX, PART X, and PART XI
parts_ix_x_xi = f"""

---

# PART IX: VERIFIED FACT SHEET & ARCHITECTURAL BASELINE REFERENCE

*(Source: `verification/2/verified_fact_sheet.md`, verified against `cricket_stats.db`, `app.py`, `rbac.py`, `migrations.py`, and test executions).*

{fact_sheet}

---

# PART X: COMPREHENSIVE VERIFICATION QUESTIONNAIRE & EVIDENCE-BACKED ANSWERS (ROUND 1: Q1 TO Q94)

*(Source: `verification/1/ANSWERS.md` - Evidence-backed empirical answers covering the complete system architecture, database queries, security mechanisms, API routes, and test suite).*

{answers_r1}

---

# PART XI: FOLLOW-UP VERIFICATION & INCONSISTENCY RESOLUTIONS (ROUND 2: C1 TO C18)

*(Source: `verification/2/ANSWERS_ROUND2.md` - Conclusive resolutions to contradictions C1 through C18, settling guest access boundaries, table naming, exact role values, and complete screenshot evidence).*

{answers_r2}
"""

cd = cd + parts_ix_x_xi

# Apply rule R-02: Zero em dashes in final output
cd = strip_em_dashes(cd)

with open(os.path.join(BASE_DIR, 'complete-detail.md'), 'w', encoding='utf-8') as f:
    f.write(cd)

print(f"complete-detail.md updated successfully! Total length: {len(cd)} characters.")
