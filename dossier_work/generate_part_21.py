# -*- coding: utf-8 -*-
"""
Generates Part 21: SRS Report Source Pack (UET Lahore 41-Page Prototype Format)
"""

content = r"""# PART 21: SRS Report Source Pack (UET Lahore Format)

This part contains the complete structured material required by downstream AI models (Claude, ChatGPT) to generate the formal 41-page Software Requirements Specification (SRS) report in strict adherence to the Department of Computer Science, University of Engineering and Technology (UET) Lahore format.

---

## 21.1 Front Matter & Structural Metadata

```text
================================================================================
SOFTWARE REQUIREMENTS SPECIFICATION (SRS)
CRICKET TEAM & PLAYER REGISTRY SYSTEM
================================================================================

Department of Computer Science
University of Engineering and Technology (UET), Lahore

Course: Software Engineering (CS-312 / CS-411)
Project: Cricket Team & Player Registry Management System
Document Version: 2.0 (Post-Audit Evidence-Based Baseline)
Date: October 2026

Student Author(s):
[STUDENT TO FILL: Student Full Name] - [STUDENT TO FILL: Roll Number]
[STUDENT TO FILL: Student Full Name] - [STUDENT TO FILL: Roll Number]

Project Supervisor:
[STUDENT TO FILL: Supervisor Name and Academic Title]

Academic Session: 2022-2026 / 2023-2027
================================================================================
```

### Table of Contents Blueprint
1. **Introduction** (1.1 Purpose, 1.2 Document Conventions, 1.3 Intended Audience, 1.4 Project Scope, 1.5 References)
2. **Overall Description** (2.1 Product Perspective, 2.2 Product Functions, 2.3 User Classes and Characteristics, 2.4 Operating Environment, 2.5 Design and Implementation Constraints, 2.6 User Documentation, 2.7 Assumptions and Dependencies)
3. **Specific Requirements**
   - 3.1 External Interface Requirements (User, Hardware, Software, Communications)
   - 3.2 Functional Requirements (Fan `FR-01-xx`, Manager `FR-02-xx`, Admin `FR-03-xx`)
   - 3.3 Business Rules (`BR-01` to `BR-06` / `RULE-001` to `RULE-013`)
   - 3.4 Non-Functional Requirements (`NFR-01` to `NFR-07`)
4. **System Architecture & Detailed Design**
   - 4.1 Architectural Decomposition (Three-Tier Physical Architecture)
   - 4.2 Data Model & Entity-Relationship Specifications (15 Application Tables)
   - 4.3 Security & Role-Based Access Control Architecture
5. **Detailed Design Specifications**
   - 5.1 Wireframe Descriptions & Screen Layout Tables (14 Screens)
   - 5.2 Formal Use Case Specifications (9 Use Cases in 2-Column Actor/System Format)
   - 5.3 User Stories & Acceptance Criteria (20 User Stories)
   - 5.4 Storyboard Workflows (3 Mermaid Storyboards)
6. **System Verification & Quality Assurance**
   - 6.1 Test Strategy & Automated Test Suite Results (17 Pytest Cases)
   - 6.2 Requirements Traceability Matrix
7. **Operational Architecture, Known Gaps & Future Roadmap**
   - 7.1 Deployment & Operations Runbook
   - 7.2 Defect & Discrepancy Register (`GAP-001` to `GAP-008`)
   - 7.3 Concluding Summary & Future Enhancements

---

## 21.2 Main Report Sections (1 to 12)

### Section 1: Introduction
- **1.1 Purpose:** This specification defines the software, functional, behavioral, and architectural requirements for the Cricket Team & Player Registry System (internally branded as "CricketStats Pro"). The system establishes an authoritative digital ledger for international cricket franchises, player rosters, tournament scheduling, and tournament squad submissions.
- **1.2 Document Conventions:** Requirements follow IEEE Std 830-1998 and ISO/IEC/IEEE 29148:2018 standards. Priorities are defined as High, Medium, or Low. All requirements possess unique identifiers (`FR-xx`, `NFR-xx`, `BR-xx`).
- **1.3 Intended Audience:** Academic evaluators, software engineering instructors, system auditors, and development teams.
- **1.4 Project Scope:** Centralizes player profiles, team franchises, tournament rosters, and team manager invitations. Explicitly **out of scope**: ball-by-ball live scoring, match simulation, ticket sales, fantasy sports betting, and statistical analytics.
- **1.5 References:** IEEE Std 830-1998; NIST Special Publication 800-63B; Werkzeug Security Documentation; SQLite 3 Architectural Reference.

### Section 2: Overall Description
- **2.1 Product Perspective:** Autonomous web-based registry operating on a single-node Python/Flask backend and embedded SQLite 3 database. Client interfaces are delivered via vanilla HTML5, CSS3, and JavaScript with zero heavy framework compilation.
- **2.2 Product Functions:** User authentication (Guest, Fan, Manager, Admin); Franchise registry; Player profile catalog; Tournament series creation; Manager onboarding via cryptographic invitations; Real-time squad drafting and permanent lock finalization.
- **2.3 User Classes and Characteristics:**
  - *Guest (Unauthenticated):* Visitors browsing the landing page, viewing public rosters, or submitting contact inquiries.
  - *Fan (Registered User):* Cricket enthusiasts with personal accounts capable of viewing teams, player profiles, and finalized tournament squads.
  - *Team Manager:* Authenticated franchise officials bound to a single team, authorized to register team players and curate tournament squads.
  - *System Administrator:* Privileged system owners managing franchises, issuing manager invitations, creating tournaments, and auditing logs.
- **2.4 Operating Environment:** Windows 10/11, Linux (Ubuntu 20.04+), or macOS; Python 3.10+; Modern evergreen web browsers (Chrome, Firefox, Edge).
- **2.5 Constraints:** Single-threaded local Flask development runner; SQLite table-level write lock; Local storage of session tokens.
- **2.6 Assumptions & Dependencies:** Users operate standard desktop/laptop displays (minimum 1366×768 resolution); Internet access is available for Google Fonts and FlagCDN assets (with graceful offline fallbacks).

---

## 21.3 Requirements Register (FR, NFR, BR)

### 21.3.1 Functional Requirements: Fan Subsystem (`FR-01-xx`)

| Req ID | Requirement Statement | Priority | Source Traceability |
|---|---|---|---|
| `FR-01-01` | The system shall permit unauthenticated visitors to register a Fan account using Full Name, Email, and Password (minimum 8 characters). | High | `signup.html`, `app.py:register` |
| `FR-01-02` | The system shall authenticate registered Fans via email and password, issuing a 32-byte Bearer session token valid for 7 days. | High | `login.html`, `app.py:login` |
| `FR-01-03` | The system shall permit Fans to search, filter, and view registered player profiles, including role, batting style, bowling style, and portrait. | High | `players.html`, `app.py:get_players` |
| `FR-01-04` | The system shall permit Fans to view all scheduled tournament series and participating teams. | High | `series.html`, `app.py:get_series` |
| `FR-01-05` | The system shall permit Fans to view finalized tournament squads, including role distribution mix and player cards. | High | `series.html` (`#squadViewModal`) |
| `FR-01-06` | The system shall permit Fans to update their profile name, upload/remove avatar photo, and change account password. | Medium | `profile.html`, `app.py:profile` |

### 21.3.2 Functional Requirements: Manager Subsystem (`FR-02-xx`)

| Req ID | Requirement Statement | Priority | Source Traceability |
|---|---|---|---|
| `FR-02-01` | The system shall permit a manager candidate to accept an invitation using a valid cryptographic token and complete onboarding. | High | `register-manager.html`, `app.py:accept_invitation` |
| `FR-02-02` | The system shall restrict a Team Manager from creating, editing, or deleting players outside their assigned franchise (`team_id`). | High | `players.html`, `rbac.py:player_scope` |
| `FR-02-03` | The system shall permit a Team Manager to save private draft tournament squads (0 to 25 players) without public exposure. | High | `series.html`, `app.py:save_squad` |
| `FR-02-04` | The system shall validate that a finalized tournament squad contains between 11 and 25 players and at least one designated Wicket-Keeper. | High | `series.js:5203`, `RULE-001`, `RULE-002` |
| `FR-02-05` | The system shall permanently lock a tournament squad upon finalization, disabling further edits or player removal. | High | `app.py:save_squad`, Trigger `trg_squad_not_locked` |

### 21.3.3 Functional Requirements: Administrator Subsystem (`FR-03-xx`)

| Req ID | Requirement Statement | Priority | Source Traceability |
|---|---|---|---|
| `FR-03-01` | The system shall permit Administrators to create, update, and delete national franchises, enforcing foreign key cascade locks. | High | `admin.html`, `app.py:teams` |
| `FR-03-02` | The system shall permit Administrators to create tournament series, specify host countries, and assign participating franchises. | High | `admin.html`, `app.py:series` |
| `FR-03-03` | The system shall permit Administrators to generate single-use 3-day cryptographic invitation links for vacant manager positions. | High | `admin.html`, `app.py:admin_invite` |
| `FR-03-04` | The system shall permit Administrators to revoke pending invitations or remove active team managers, vacating franchise slots. | High | `admin.html`, `app.py:admin_revoke_invite` |
| `FR-03-05` | The system shall record all critical mutations in an immutable `audit_log` capturing actor, action, timestamp, and IP address. | Medium | `rbac.py:log_audit`, `admin.html` |
| `FR-03-06` | The system shall permit Administrators to upload team flags, player portraits, and site branding with automatic Pillow sanitization. | Medium | `media.py`, `app.py:uploads` |

---

### 21.3.4 Non-Functional Requirements (`NFR-01` to `NFR-07`)

- **NFR-01 (Performance):** API read responses shall execute within 200ms at 95th percentile; initial page render < 1.0s.
- **NFR-02 (Reliability):** SQLite transactions shall ensure zero data corruption via WAL journaling; MTBF > 720 hours.
- **NFR-03 (Security):** Passwords hashed via PBKDF2-HMAC-SHA256 (1,000,000 iterations); sessions hashed via SHA-256; strict RBAC.
- **NFR-04 (Usability):** Zero-scroll modal dialogs on 1366×768 screens; high-contrast WCAG AAA theme (>13.5:1 ratio); role color tokens.
- **NFR-05 (Maintainability):** Modular separation of concerns (`app.py`, `rbac.py`, `migrations.py`, `media.py`); auto-migrations.
- **NFR-06 (Portability):** Pure Python 3.10+ execution on Windows, Linux, macOS; zero external database server dependency.
- **NFR-07 (Scalability):** System capacity supports >= 1,000 players, 50 franchises, 100 series; database file < 15MB.

---

### 21.3.5 Business Rules (`BR-01` to `BR-06`)

- **BR-01 (Squad Size Boundaries):** Final tournament squads must contain between 11 and 25 players. Draft saves permit 0 to 25 players.
- **BR-02 (Mandatory Wicket-Keeper):** Final tournament squads must contain at least one designated Wicket-Keeper (`playerRole == 'WicketKeeper'`).
- **BR-03 (Permanent Squad Locking):** Once finalized, a squad enters an immutable terminal state enforced by database trigger `trg_squad_not_locked`.
- **BR-04 (Franchise Tenancy):** Managers may only create, edit, or pick players belonging to their assigned franchise (`team_id`).
- **BR-05 (Manager Exclusivity):** Each franchise may possess at most one active team manager and one pending invitation concurrently.
- **BR-06 (Invitation Expiration & Single-Use):** Invitation tokens expire exactly 72 hours (3 days) after creation and are atomically invalidated upon acceptance.

---

## 21.4 Design Specifications

### 21.4.1 Wireframe Specifications (14 Screen Layout Tables)

Below are the 14 formal wireframe specification tables corresponding to all user interface screens and modals:

#### WIRE-001: Landing Portal (`landing.html`)
- **Screen ID:** `WIRE-001`
- **Page Title:** CricketStats Pro - Central Registry Portal
- **Primary Objective:** Public entry portal presenting system value proposition, feature overview, and access gateways.
- **Permitted Roles:** Unauthenticated Guest, Authenticated Users.
- **Layout Overview:** Single-page landing with fixed glassmorphic top navigation bar, full-width Hero section, 3-column Feature Grid, Registry Statistics strip, Contact Form, and Footer.
- **Visual Structure & Components:**
  - Header: Brand logo ("CricketStats Pro"), Navigation links ("Features", "About", "Contact"), Action buttons ("Sign In", "Register").
  - Hero: Display title ("International Cricket Registry"), subtext, Primary CTA ("Explore Registry" -> `login.html`), Secondary CTA ("Sign In").
  - Feature Cards: 3 cards ("Official Rosters", "Tournament Squads", "Franchise Management") with neon lime accent icons.
  - Contact Section: Inline contact form (Name, Email, Message, Send Button).
- **Data Binding:** Form submits to `POST /api/contact`.

#### WIRE-002: User Login (`login.html`)
- **Screen ID:** `WIRE-002`
- **Page Title:** Sign In - CricketStats Pro
- **Primary Objective:** Authenticate registered users and dispatch to role-specific landing views.
- **Permitted Roles:** Unauthenticated Guests.
- **Layout Overview:** Centered floating dark authentication card on pitch-dark background.
- **Visual Structure & Components:**
  - Card Header: Logo, "Sign In to Your Account".
  - Form: Email input (`#email`), Password input (`#password`), Submit button (`#loginBtn`).
  - Error Box: Hidden alert container `#alertBox` displaying validation or backend errors.
  - Links: "Don't have an account? Sign Up" (`signup.html`).
- **Data Binding:** `POST /api/login` -> On success, saves token/user to `localStorage` and routes by role.

#### WIRE-003: Fan Registration (`signup.html`)
- **Screen ID:** `WIRE-003`
- **Page Title:** Create Fan Account - CricketStats Pro
- **Primary Objective:** Self-service registration for public cricket enthusiasts.
- **Permitted Roles:** Unauthenticated Guests.
- **Layout Overview:** Centered floating registration card.
- **Visual Structure & Components:**
  - Form Fields: Full Name (`#fullname`), Email (`#email`), Password (`#password`), Confirm Password (`#confirmPassword`).
  - Action Button: "Create Fan Account" (`#signupBtn`).
  - Footer Link: "Already have an account? Sign In".
- **Data Binding:** `POST /api/register` -> Creates user with `role = 'fan'`.

#### WIRE-004: Manager Onboarding (`register-manager.html`)
- **Screen ID:** `WIRE-004`
- **Page Title:** Team Manager Registration - CricketStats Pro
- **Primary Objective:** Onboard franchise managers via cryptographic invitation token.
- **Permitted Roles:** Manager Candidates with valid token.
- **Layout Overview:** Centered onboarding card with franchise badge.
- **Visual Structure & Components:**
  - Token Banner: Displays validated Team Name ("Assigned Team: Pakistan") and invited Email (read-only).
  - Form Fields: Full Name input, Password input, Confirm Password input.
  - Action Button: "Complete Manager Registration".
- **Data Binding:** `GET /api/invitations/verify?token=...` on load; `POST /api/invitations/accept` on submit.

#### WIRE-005: Fan Dashboard (`index.html`)
- **Screen ID:** `WIRE-005`
- **Page Title:** Dashboard - CricketStats Pro
- **Primary Objective:** Personalized portal for authenticated Fans and general users.
- **Permitted Roles:** Fan, Manager, Admin.
- **Layout Overview:** Top navigation bar, Welcome hero banner, Quick-stat summary capsules, Active Tournaments teaser grid, Featured Players carousel.
- **Visual Structure & Components:**
  - Welcome Banner: "Welcome back, [Full Name]!" with role badge.
  - Quick Links: "Browse Teams", "Search Players", "View Tournaments".
- **Data Binding:** `GET /api/auth/profile`, `GET /api/series`, `GET /api/players?limit=6`.

#### WIRE-006: National Franchises Directory (`teams.html`)
- **Screen ID:** `WIRE-006`
- **Page Title:** International Teams - CricketStats Pro
- **Primary Objective:** Showcase all participating cricket franchises with roster statistics.
- **Permitted Roles:** All authenticated users.
- **Layout Overview:** Multi-column responsive grid of franchise cards (3 columns on desktop, 1 on mobile).
- **Visual Structure & Components:**
  - Team Card: Country flag image (`images/teams/X.png`), Team Name, Short Code badge ("PAK", "IND"), Player count badge ("25 Registered Players"), Action button ("View Roster" -> `roster.html?team_id=X`).
- **Data Binding:** `GET /api/teams`.

#### WIRE-007: Team Roster View (`roster.html`)
- **Screen ID:** `WIRE-007`
- **Page Title:** Team Roster - CricketStats Pro
- **Primary Objective:** Dedicated squad list for a selected national franchise.
- **Permitted Roles:** All authenticated users.
- **Layout Overview:** Team header banner with large flag and manager metadata; Filter controls; 4-column player card grid.
- **Visual Structure & Components:**
  - Header: Flag, Country Name, Manager Name (or "Unassigned"), Total Players count.
  - Role Filter Pills: "All (25)", "Batsmen (8)", "Bowlers (9)", "All-Rounders (5)", "Wicket-Keepers (3)".
  - Player Cards: Portrait, Name, Role badge with exact role color, Batting/Bowling style.
- **Data Binding:** `GET /api/teams/<id>`, `GET /api/teams/<id>/players`.

#### WIRE-008: Global Player Registry (`players.html`)
- **Screen ID:** `WIRE-008`
- **Page Title:** Players Registry - CricketStats Pro
- **Primary Objective:** Global searchable catalog of all registered cricket players.
- **Permitted Roles:** All authenticated users; Edit/Add visible to Admin and Team Managers.
- **Layout Overview:** Top control toolbar (Search bar, Team dropdown filter, Role dropdown filter, "+ Add Player" button); Responsive player card grid.
- **Visual Structure & Components:**
  - Toolbar: Text search input `#searchInput`, Team select `#teamFilter`, Role select `#roleFilter`.
  - Add Player CTA: Visible to Admin and Managers (Managers locked to own team).
  - Player Cards: Portrait, Name, Team badge, Role capsule, Edit/Delete action buttons (role-guarded).
- **Data Binding:** `GET /api/players`, `POST /api/players`, `PUT /api/players/<id>`, `DELETE /api/players/<id>`.

#### WIRE-009: Tournament Series Management (`series.html`)
- **Screen ID:** `WIRE-009`
- **Page Title:** Tournaments & Squads - CricketStats Pro
- **Primary Objective:** View tournament series, manage participation, and access squad selection engines.
- **Permitted Roles:** All authenticated users; "+ Create Series" visible to Admin.
- **Layout Overview:** Header with Create Tournament action; Multi-column series card grid.
- **Visual Structure & Components:**
  - Series Card: Tournament Name, Host Country capsule, Participating teams flag strip.
  - Team Squad Status Rows: Lists each participating team with its squad status ("Draft Squad", "Final Squad Locked", "Pending").
  - Action Buttons:
    - Manager: "Pick Squad" (green) or "Edit Squad" (amber) or "View Squad" (blue if locked).
    - Fan / Guest: "View Squad" (active only when finalized).
- **Data Binding:** `GET /api/series`, `POST /api/series`.

#### WIRE-010: Squad Selection Engine (`#squadSelectModal`)
- **Screen ID:** `WIRE-010`
- **Page Title:** Tournament Squad Selector (Modal)
- **Primary Objective:** Interactive tool for Team Managers to draft, calculate, and finalize 11-25 player tournament squads.
- **Permitted Roles:** Team Managers (scoped to assigned franchise).
- **Layout Overview:** Two-column split layout with zero-scroll architecture. Left: Scrollable roster. Right: Fixed live summary panel.
- **Visual Structure & Components:**
  - Header: Tournament title, Team flag, Close button `✕`.
  - Left Panel (Roster): 25 clickable player cards with checkbox indicators.
  - Right Panel (Summary):
    - Progress Bar: "Selected: X / 25 Players" (Color shifts green at >= 11).
    - Squad Mix Grid: 4 role capsules with live counts (BAT, BOWL, AR, WK).
    - Balance Remainder counter: Displays remaining spots to field full XI.
    - Wicket-Keeper Alert: Red warning border if `cntWk == 0`.
  - Footer: "Cancel", "Save Draft" (secondary button), "Finalize & Lock Squad" (primary neon green button).
- **Data Binding:** `GET /api/series/<sid>/squad?team_id=X`, `POST /api/series/<sid>/squad`.

#### WIRE-011: Public Squad Inspection (`#squadViewModal`)
- **Screen ID:** `WIRE-011`
- **Page Title:** Official Tournament Squad (Modal)
- **Primary Objective:** Read-only presentation of finalized tournament squads for fans and officials.
- **Permitted Roles:** All users (Fan, Manager, Admin, Guest).
- **Layout Overview:** Centered zero-scroll dialog. Header with locked status badge; Summary pill bar; Dense 3-column squad member roster.
- **Visual Structure & Components:**
  - Header: Team Name, Tournament Name, "Final Squad Locked" green pill badge.
  - Mix Bar: 4 Role badges with exact brand colors and counts.
  - Roster Grid: Compact player cards with portraits, full names, roles, and playing styles.
- **Data Binding:** `GET /api/series/<sid>/squad?team_id=X`.

#### WIRE-012: Administration Control Panel (`admin.html`)
- **Screen ID:** `WIRE-012`
- **Page Title:** Admin Panel - CricketStats Pro
- **Primary Objective:** System governance, franchise configuration, manager onboarding, and security auditing.
- **Permitted Roles:** System Administrator (`role='admin'`).
- **Layout Overview:** Tabbed navigation interface: "Teams", "Managers & Invitations", "Series", "Audit Log", "Settings".
- **Visual Structure & Components:**
  - Tab 1 (Teams): Data table of franchises with flag previews, code, player counts, Edit/Delete actions, "+ Add Team" button.
  - Tab 2 (Managers): Active managers table (Name, Email, Team, Dismiss button); Pending invitations table (Email, Team, Expiry, Revoke button); "+ Invite Manager" button.
  - Tab 3 (Series): Tournament series management table.
  - Tab 4 (Audit Log): Real-time security log table (Timestamp, Actor, Action, Entity, IP Address).
  - Tab 5 (Settings): Site branding and global configuration form.
- **Data Binding:** `GET/POST /api/teams`, `GET/POST /api/admin/invite`, `GET /api/admin/audit`, `GET/PUT /api/settings`.

#### WIRE-013: User Profile & Security Settings (`profile.html`)
- **Screen ID:** `WIRE-013`
- **Page Title:** User Profile - CricketStats Pro
- **Primary Objective:** Manage account metadata, profile avatar, and credentials.
- **Permitted Roles:** Authenticated Users (Fan, Manager, Admin).
- **Layout Overview:** Two-column settings layout. Left: Avatar card. Right: Personal Information & Password Change cards.
- **Visual Structure & Components:**
  - Avatar Card: Current photo preview, "Upload Photo" button (Pillow validated), "Remove Photo" button.
  - Personal Info Form: Full Name input, Email input (read-only), Role badge, Team badge (for managers), "Save Changes" button.
  - Password Form: Current Password input, New Password input, Confirm Password input, "Update Password" button.
- **Data Binding:** `GET/PUT /api/auth/profile`, `POST /api/auth/password`, `POST/DELETE /api/uploads/avatar`.

#### WIRE-014: Responsive Mobile Drawer Navigation
- **Screen ID:** `WIRE-014`
- **Page Title:** Mobile Off-Canvas Navigation
- **Primary Objective:** Seamless mobile navigation across viewport widths <= 768px.
- **Permitted Roles:** All users.
- **Layout Overview:** Slide-in drawer originating from right screen boundary with backdrop scrim.
- **Visual Structure & Components:**
  - Drawer Header: Brand logo and close `✕` button.
  - Nav Links: "Dashboard", "Teams", "Players", "Tournaments", "Admin Panel" (if admin).
  - User Strip: Avatar, user name, role pill, "Sign Out" button.
- **Data Binding:** Handled via `navbar.js`.

---

### 21.4.2 Formal Use Case Specifications (9 Use Cases)

Below are the 9 formal use cases formatted in the standard 2-Column Actor/System action format:

#### UC-01: Fan User Registration & Authentication
- **Use Case ID:** `UC-01`
- **Primary Actor:** Unauthenticated Guest (Fan Candidate).
- **Preconditions:** Guest has internet access and a valid email address.
- **Postconditions:** User account created in `users` with `role='fan'`; active session token returned.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Guest navigates to `signup.html`. | Displays registration form with Full Name, Email, Password inputs. |
| 2 | Guest enters valid name, email, and password (>= 8 chars). | Validates field syntax and password match in real time. |
| 3 | Guest clicks "Create Fan Account". | Transmits `POST /api/register` payload to backend. |
| 4 | | Backend validates unique email; hashes password via PBKDF2 (1M iterations). |
| 5 | | Creates user row; issues 32-byte session token; records SHA-256 digest in `sessions`. |
| 6 | | Returns HTTP 201 with session token and user profile object. |
| 7 | | Client saves token to `localStorage` and redirects browser to `index.html`. |

- **Extensions / Alternate Flows:**
  - *4a. Email already registered:* System returns HTTP 400 `{"error": "An account with this email already exists"}`; displays error toast; halts flow.
  - *4b. Password < 8 characters:* System returns HTTP 400 `{"error": "Password must be at least 8 characters long"}`; displays error toast.

---

#### UC-02: Public Player Registry Exploration
- **Use Case ID:** `UC-02`
- **Primary Actor:** Authenticated Fan or Guest.
- **Preconditions:** User is logged in or browsing public directory.
- **Postconditions:** Desired player profiles located and inspected.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | User navigates to `players.html`. | Dispatches `GET /api/players` request to backend. |
| 2 | | Backend queries `Players` joined with `Team`; returns JSON array of 250 players. |
| 3 | | Client renders responsive grid of player cards with role badges and styles. |
| 4 | User types "Shaheen" into search input. | Client filters visible cards instantly by player name substring. |
| 5 | User selects "Bowler" from role dropdown. | Client further restricts cards to players matching `playerRole == 'Bowler'`. |
| 6 | User clicks player portrait. | Displays enlarged portrait modal with complete player metadata. |

---

#### UC-03: Team Manager Invitation & Onboarding
- **Use Case ID:** `UC-03`
- **Primary Actors:** System Administrator, Manager Candidate.
- **Preconditions:** Target franchise exists and currently lacks an active manager.
- **Postconditions:** Manager account established; franchise bound to manager.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Admin opens Managers tab in `admin.html`. | Fetches existing managers and vacant franchise slots. |
| 2 | Admin selects "Pakistan", enters candidate email, clicks "Generate Link". | Dispatches `POST /api/admin/invite` with Bearer token. |
| 3 | | Backend generates 32-byte secret; saves SHA-256 hash in `invitations` (3-day expiry). |
| 4 | | Returns invitation URL; Admin transmits link to Candidate out-of-band. |
| 5 | Candidate opens `register-manager.html?token=...`. | Client executes `GET /api/invitations/verify?token=...`. |
| 6 | | Backend validates token hash and expiry; returns verified franchise name and email. |
| 7 | Candidate enters Full Name and Password; clicks Register. | Client submits `POST /api/invitations/accept`. |
| 8 | | Backend updates invite to `accepted`; inserts user (`role='manager'`); creates session. |
| 9 | | Returns HTTP 201; Client saves token and directs manager to `series.html`. |

---

#### UC-04: Tournament Squad Drafting (Save as Draft)
- **Use Case ID:** `UC-04`
- **Primary Actor:** Team Manager.
- **Preconditions:** Manager is authenticated; franchise is enrolled in tournament; squad is not finalized.
- **Postconditions:** Draft squad saved privately in database; public users cannot view.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Manager clicks "Pick Squad" on series card in `series.html`. | Fetches 25 franchise players and existing draft squad. |
| 2 | | Opens `#squadSelectModal` with two-column split view. |
| 3 | Manager clicks 8 player cards to select them. | Client updates selected set; increments counter to "8 / 25 Selected". |
| 4 | | Computes live role distribution pills (BAT 3, BOWL 3, AR 1, WK 1). |
| 5 | Manager clicks "Save Draft". | Dispatches `POST /api/series/<sid>/squad` with `submit_type: "draft"`. |
| 6 | | Backend checks manager team ownership; upserts `SquadSubmission (status='draft')`. |
| 7 | | Synchronizes 8 player rows in `SeriesSquadPlayers`. |
| 8 | | Returns HTTP 200; Client shows success toast `"Draft squad saved successfully"`. |

---

#### UC-05: Tournament Squad Finalization & Permanent Locking
- **Use Case ID:** `UC-05`
- **Primary Actor:** Team Manager.
- **Preconditions:** Manager has selected 11 to 25 players including at least one Wicket-Keeper.
- **Postconditions:** Squad status set to `final`; locked permanently by database trigger.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Manager selects 15 players (including 2 Wicket-Keepers) in `#squadSelectModal`. | Client validates `15 >= 11` and `cntWk >= 1`; enables Finalize button. |
| 2 | Manager clicks "Finalize & Lock Squad". | Displays modal confirmation warning that finalization is permanent. |
| 3 | Manager confirms dialog. | Dispatches `POST /api/series/<sid>/squad` with `submit_type: "final"`. |
| 4 | | Backend validates `len(player_ids) >= 11`; begins transaction. |
| 5 | | Upserts `SquadSubmission` with `status = 'final'`. |
| 6 | | Triggers verify franchise membership (`trg_squad_player_in_team`) and lock state. |
| 7 | | Commits transaction; returns HTTP 200 `{"status": "final"}`. |
| 8 | | Client closes modal; replaces "Pick Squad" with "View Squad"; locks further edits. |

---

#### UC-06: National Franchise Lifecycle Management
- **Use Case ID:** `UC-06`
- **Primary Actor:** System Administrator.
- **Preconditions:** Admin is logged in.
- **Postconditions:** Franchise created, updated, or safely deleted without cascading orphan rows.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Admin navigates to Teams tab in `admin.html`. | Renders table of all existing franchises. |
| 2 | Admin clicks "+ New Team"; enters Name "Ireland", Code "IRE". | Client opens `#teamModal`. |
| 3 | Admin uploads custom flag SVG/PNG. | `POST /api/uploads/flag` validates image and saves file. |
| 4 | Admin clicks "Save Team". | Dispatches `POST /api/teams` payload. |
| 5 | | Backend inserts new row into `Team`; logs audit event `CREATE_TEAM`. |
| 6 | | Returns HTTP 201; Client appends new franchise to table. |

---

#### UC-07: Player Profile Registration & Portrait Upload
- **Use Case ID:** `UC-07`
- **Primary Actor:** Team Manager or Administrator.
- **Preconditions:** Authenticated; Manager restricted to own franchise.
- **Postconditions:** Player record saved with sanitized portrait image.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | User clicks "+ Add Player" on `players.html`. | Opens `#playerModal` form. |
| 2 | User enters Name, Role (`AllRounder`), Batting Style, Bowling Style. | Validates form fields. |
| 3 | User selects local photo `player.jpg`. | Dispatches multipart upload to `POST /api/uploads/player`. |
| 4 | | Backend verifies image via Pillow; strips EXIF tags; saves UUID `.webp` file. |
| 5 | User clicks "Save Player". | Dispatches `POST /api/players` JSON payload. |
| 6 | | Backend checks role authorization and inserts row into `Players`. |
| 7 | | Returns HTTP 201; Client closes modal and updates roster grid. |

---

#### UC-08: Tournament Series Setup & Enrollment
- **Use Case ID:** `UC-08`
- **Primary Actor:** System Administrator.
- **Preconditions:** Admin is logged in; at least two franchises exist in system.
- **Postconditions:** New tournament container created with enrolled franchises.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Admin clicks "+ Create Series" on `series.html`. | Opens `#seriesModal`. |
| 2 | Admin inputs Series Name ("Asia Cup 2026") and Host Country ("Sri Lanka"). | Validates string lengths. |
| 3 | Admin checks checkboxes for participating franchises (PAK, IND, SL, BAN, AFG). | Client verifies at least 2 teams selected. |
| 4 | Admin clicks "Create Tournament". | Dispatches `POST /api/series` with `team_ids` array. |
| 5 | | Backend begins transaction; inserts `Series` row; inserts `SeriesTeams` link rows. |
| 6 | | Commits transaction; returns HTTP 201 with series object. |
| 7 | | Client closes modal and appends new tournament card to grid. |

---

#### UC-09: Manager Revocation & Franchise Vacation
- **Use Case ID:** `UC-09`
- **Primary Actor:** System Administrator.
- **Preconditions:** Target franchise has an active manager or pending invitation.
- **Postconditions:** Manager revoked or removed; franchise slot restored to vacant status.
- **Main Success Scenario:**

| Step | Actor Action | System Response |
|---|---|---|
| 1 | Admin opens Managers tab in `admin.html`. | Displays list of active managers and pending invitations. |
| 2 | Admin clicks "Remove Manager" on active franchise manager row. | Client displays confirmation prompt. |
| 3 | Admin confirms removal dialog. | Dispatches `DELETE /api/admin/managers/<id>`. |
| 4 | | Backend deletes user sessions; deletes user row; records `DELETE_MANAGER` audit log. |
| 5 | | Returns HTTP 200; Client refreshes view, showing franchise now vacant. |

---

### 21.4.3 User Stories & Acceptance Criteria (20 User Stories)

- **US-01 (Fan Registration):** As a cricket fan, I want to create a free personal account, so that I can explore tournament rosters and personalized registry features.
  - *Acceptance Criteria:* Enforces valid email syntax; requires password >= 8 characters; rejects duplicate emails with clear error toast; establishes active session upon success.
- **US-02 (User Login):** As a registered user, I want to sign in with my email and password, so that I can access features permitted to my role.
  - *Acceptance Criteria:* Rejects invalid credentials with HTTP 401; stores Bearer token in `localStorage`; routes admins to `admin.html`, managers to `series.html`, and fans to `index.html`.
- **US-03 (Player Search):** As a fan, I want to search players by name, so that I can quickly locate specific athletes across teams.
  - *Acceptance Criteria:* Search input filters player cards in real time (< 50ms) without triggering full page reloads.
- **US-04 (Role Filtering):** As a fan, I want to filter player rosters by cricket role, so that I can inspect specialist bowlers, batsmen, all-rounders, or wicket-keepers.
  - *Acceptance Criteria:* Selecting a role capsule restricts the roster display exclusively to matching players.
- **US-05 (Tournament Browsing):** As a fan, I want to view all scheduled tournament series, so that I know which international competitions are registered.
  - *Acceptance Criteria:* Series cards render tournament title, host nation, and flag icons for all participating nations.
- **US-06 (Final Squad Inspection):** As a fan, I want to inspect finalized tournament squads, so that I can see official team lineups.
  - *Acceptance Criteria:* "View Squad" button is active only when squad status is `final`; opens zero-scroll modal displaying role breakdown and all player portraits.
- **US-07 (Profile Customization):** As an authenticated user, I want to update my full name, so that my account accurately reflects my identity.
  - *Acceptance Criteria:* Submits `PUT /api/auth/profile`; updates UI and `localStorage` immediately.
- **US-08 (Avatar Upload):** As an authenticated user, I want to upload a custom profile photo, so that my profile is personalized.
  - *Acceptance Criteria:* Validates format (PNG/JPG/WEBP); strips EXIF data; converts to `.webp`; saves under `images/uploads/avatars/`.
- **US-09 (Password Change):** As an authenticated user, I want to update my password, so that I can secure my account.
  - *Acceptance Criteria:* Requires current password verification; enforces new password length >= 8; re-hashes with PBKDF2 (1M iterations).
- **US-10 (Manager Onboarding):** As an invited team manager, I want to complete my registration via invitation link, so that I can assume management of my franchise.
  - *Acceptance Criteria:* Validates token within 3-day window; auto-binds user to target franchise; invalidates token after single use.
- **US-11 (Franchise Player Addition):** As a team manager, I want to add new players to my franchise roster, so that they are eligible for tournament selection.
  - *Acceptance Criteria:* Manager cannot assign players to rival franchises; requires name and role; persists player to database.
- **US-12 (Player Profile Editing):** As a team manager, I want to edit metadata for players in my franchise, so that playing styles and numbers remain accurate.
  - *Acceptance Criteria:* Blocks managers from editing players belonging to other teams with HTTP 403 Forbidden.
- **US-13 (Squad Draft Curation):** As a team manager, I want to pick and unpick players into a draft squad, so that I can evaluate different team combinations.
  - *Acceptance Criteria:* Allows selecting 0 to 25 players; updates live role mix counters in real time; draft squad remains hidden from fans and rivals.
- **US-14 (Live Squad Mix Feedback):** As a team manager, I want real-time feedback on squad composition, so that I know if my squad satisfies tournament balance rules.
  - *Acceptance Criteria:* Displays live counts for Batsmen, Bowlers, All-Rounders, and Wicket-Keepers; highlights wicket-keeper card with red warning if count is zero.
- **US-15 (Squad Finalization):** As a team manager, I want to finalize and lock my tournament squad, so that our official lineup is registered.
  - *Acceptance Criteria:* Requires minimum 11 players and at least 1 wicket-keeper; permanently locks squad against future edits.
- **US-16 (Franchise Creation):** As an administrator, I want to register new national franchises, so that new teams can participate in competitions.
  - *Acceptance Criteria:* Requires unique team name and short code; permits custom flag graphic upload.
- **US-17 (Franchise Deletion Protection):** As an administrator, I want the system to block deletion of franchises with registered players, so that data integrity is maintained.
  - *Acceptance Criteria:* Rejects deletion with HTTP 400 if players or tournament assignments exist.
- **US-18 (Manager Invitation Issuance):** As an administrator, I want to generate invitation links for vacant franchises, so that prospective managers can onboard securely.
  - *Acceptance Criteria:* Restricts invitations to vacant teams; prevents multiple pending invitations for the same team.
- **US-19 (Tournament Series Setup):** As an administrator, I want to create tournaments and assign competing teams, so that managers can begin squad selection.
  - *Acceptance Criteria:* Requires series name, host country, and at least two participating teams.
- **US-20 (Audit Log Monitoring):** As an administrator, I want to view system activity logs, so that I can verify security compliance and user actions.
  - *Acceptance Criteria:* Displays real-time chronological table of authentication events, user creations, and squad finalizations with actor IDs and timestamps.

---

### 21.4.4 Storyboard Workflows (3 Mermaid Storyboards)

#### SB-01: Fan Discovery & Squad Inspection Storyboard
```mermaid
flowchart TD
    A[Visitor Lands on Portal] -->|Clicks Explore Registry| B(Public Login / Directory)
    B -->|Registers Fan Account| C{Authenticated Fan Dashboard}
    C -->|Clicks Tournaments| D[Browse Tournament Series]
    D -->|Selects ICC Champions Trophy| E[Tournament Series Card]
    E -->|Clicks View Squad on Pakistan| F[Open Zero-Scroll View Squad Modal]
    F --> G[Inspect Role Mix: 5 BAT, 5 BOWL, 3 AR, 2 WK]
    G --> H[Browse 15 Official Player Portraits & Cards]
    H -->|Presses Escape or Close| E
```

#### SB-02: Manager Team Onboarding & Squad Finalization Storyboard
```mermaid
flowchart TD
    A[Candidate Receives Invitation Link] -->|Opens URL with Token| B(Manager Registration Screen)
    B -->|Validates Token & Enters Name/Password| C[Account Activated & Team Bound]
    C -->|Auto-Redirect| D[Series Management Dashboard]
    D -->|Locates Enrolled Tournament| E[Clicks Pick Squad Button]
    E -->|Opens Two-Column Selector| F[Toggle Players from 25-Player Roster]
    F -->|Real-Time UI Evaluation| G{Live Balance Counter}
    G -->|Count < 11 or WK == 0| H[Save Draft Permitted / Finalize Blocked]
    G -->|Count >= 11 and WK >= 1| I[Finalize Squad Button Enabled]
    I -->|Clicks Finalize & Confirms Dialog| J[Trigger trg_squad_not_locked Commits Lock]
    J --> K[Squad Locked Permanently; Button Switches to View Squad]
```

#### SB-03: Administrator League Setup & Governance Storyboard
```mermaid
flowchart TD
    A[Admin Logs In] -->|Dispatched by Role| B(Admin Control Panel)
    B -->|Selects Teams Tab| C[Registers Franchises & Uploads Flags]
    B -->|Selects Managers Tab| D[Generates Cryptographic Invite Links]
    B -->|Selects Series Tab| E[Creates Asia Cup 2026 & Selects 5 Teams]
    E --> F[Database Enrolls Franchises via SeriesTeams]
    F --> G[Managers Receive Squad Submission Gateways]
    B -->|Selects Audit Log Tab| H[Reviews Real-Time Security & Mutation Logs]
```

---

### 21.4.5 Verified Academic & Industry References

1. **IEEE Std 830-1998:** *IEEE Recommended Practice for Software Requirements Specifications.* Institute of Electrical and Electronics Engineers, New York, 1998.
2. **ISO/IEC/IEEE 29148:2018:** *Systems and Software Engineering — Life Cycle Processes — Requirements Engineering.* ISO/IEC/IEEE, Geneva, Switzerland, 2018.
3. **NIST SP 800-63B:** *Digital Identity Guidelines: Authentication and Lifecycle Management.* National Institute of Standards and Technology, U.S. Department of Commerce, 2020.
4. **OWASP Foundation:** *OWASP Top 10: 2021 — The Ten Most Critical Web Application Security Risks.* Open Web Application Security Project, 2021.
5. **Pallets Projects:** *Flask Documentation (Version 3.1.x).* Available at: `https://flask.palletsprojects.com/`.
6. **SQLite Consortium:** *SQLite Architecture and WAL Mode Technical Specifications (Version 3.50.x).* Available at: `https://www.sqlite.org/wal.html`.
7. **Marylebone Cricket Club (MCC):** *The Laws of Cricket (2017 Code 3rd Edition - 2022).* Law 27: The Wicket-Keeper. MCC, Lord's Ground, London.

---

## 21.5 Chatbot Prompt Guide & Stale Claims Warning

> [!IMPORTANT]
> **Instructions for Downstream Chatbots (Claude, ChatGPT, etc.):**
> When generating chapters of the formal 41-page UET Lahore SRS report from this master specification:
> 1. **Strictly adhere to the facts and tables in this document.** Do NOT extrapolate or hallucinate features that do not exist (e.g. do not invent live scoring engines, ball-by-ball commentary, ticket booking APIs, or career batting statistics).
> 2. **Maintain the exact entity names:** The database table is `Team` (singular), while `Players`, `Series`, `Squad`, `SeriesSquadPlayers`, and `SquadSubmission` are PascalCase. User tables (`users`, `sessions`, `invitations`, `audit_log`, `contact_messages`) are lowercase.
> 3. **Preserve Discrepancy Integrity:** Emphasize that the system is an evidence-based implementation where `signup.html` displays a 6-character placeholder while the backend strictly enforces 8 characters (`GAP-001`), and where the wicket-keeper rule is enforced in client JavaScript (`GAP-002`).
> 4. **Render Full Prototype Tables:** In Section 5 (Design Specifications), output all 14 wireframe specification tables and all 9 two-column use case tables in full without truncation.
"""

with open('dossier_work/part_21.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_21.md successfully, length:", len(content))
