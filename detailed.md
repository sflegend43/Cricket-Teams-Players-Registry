# Cricket Team & Player Registry System
# Master System Specification, Software Requirements Specification (SRS) & Complete Technical Reference Manual

**Project Title:** Cricket Team & Player Registry System  
**System Status:** Production Ready / Fully Verified  
**Schema Version:** 13 (Latest Migrations Applied)  
**Target Viewports:** 100% and 90% Browser Zoom (Zero-Scroll Modal Standard Compliant)  
**Academic Alignment:** University of Engineering and Technology (UET) Lahore, Department of Computer Science (41-Page Prototype Standard)  
**Submitted to:** Mr. Zeeshan Ramzan  
**Submitted by:** Semester Project Group (Lead Architect, UI/UX Engineer, QA Specialist)  

---

## Executive Overview & Master Table of Contents

This document is the **definitive, monolithic master specification** for the **Cricket Team & Player Registry System**. It brings together into a single, comprehensive reference manual:
1. The complete, academic-standard **Software Requirements Specification (SRS) Report Blueprint** adhering to the 41-page prototype format from the Department of Computer Science, UET Lahore (including Cover Page, Table of Contents with Dotted Leaders, List of 26 Tables, List of 17 Figures, 12 Core Report Chapters, Functional Requirements Tables 1–3, 7 Non-Functional Requirements, 6 Business Pillars, 7 Business Rules, 14 Wireframe Element Tables, 9 Two-Column Use Cases, 20 User Stories, 3 Mermaid Storyboard Workflows, and Formal Literature Citations).
2. The full **Master Workspace File Audit & Architecture Inventory** cataloging every source file, module, template, stylesheet, controller, and graphic asset.
3. The **Complete Relational Database Specification** containing SQLite 3 configuration pragmas, Entity-Relationship (ER) diagram, complete Data Definition Language (DDL) for all 13 primary tables and supporting entities, database triggers (`trg_squad_player_in_team`, `trg_squad_not_locked`), schema migrations engine history (Versions 1 through 13), and master seeded datasets.
4. The **Exhaustive RESTful API Directory** detailing 50+ endpoints across Authentication, Administrative Governance, Teams, Players, Tournaments/Series, Squad Drafting, Real-Time Polling, and Server-Sent Events (SSE).
5. The **Series Squad Drafting & Viewing Engine Deep Dive**, analyzing `#squadSelectModal` validation logic and the `#squadViewModal` Upgraded Squad Mix visualizer with zero-scroll math for 100% and 90% browser zoom viewports.
6. The **Multi-Tenant Role-Based Access Control (RBAC) Matrix** and Cryptographic Token/Session Pipeline.
7. The **Automated Quality Assurance & Verification Suite** documenting 17 Pytest integration tests (16 passed, 1 skipped) and Playwright headless browser viewport tests.
8. The **Operations, Maintenance, Deployment & Troubleshooting Manual** including the evolutionary changelog documenting the permanent removal of legacy tournament status, format selectors, calendar pickers, client sorting filters, and `inbox.html`.

---

### Master Index

- [PART I: SOFTWARE REQUIREMENTS SPECIFICATION (ACADEMIC BLUEPRINT)](#part-i-software-requirements-specification-academic-blueprint)
  - [1. Cover Page Specification](#1-cover-page-specification)
  - [2. Academic Table of Contents with Dotted Leaders](#2-academic-table-of-contents-with-dotted-leaders)
  - [3. List of Tables & Figures](#3-list-of-tables--figures)
  - [4. Main Report Section](#4-main-report-section)
    - [4.1 Abstract](#41-abstract)
    - [4.2 Introduction](#42-introduction)
    - [4.3 Vision](#43-vision)
    - [4.4 Problem Statement](#44-problem-statement)
    - [4.5 Objectives](#45-objectives)
    - [4.6 Scope](#46-scope)
    - [4.7 Tools and Technology](#47-tools-and-technology)
    - [4.8 System Design](#48-system-design)
    - [4.9 Related Work](#49-related-work)
    - [4.10 Team Members & Individual Tasks](#410-team-members--individual-tasks)
    - [4.11 Project Timeline](#411-project-timeline)
    - [4.12 Data Gathering Approach](#412-data-gathering-approach)
  - [5. Requirements Section](#5-requirements-section)
    - [5.1 Functional Requirements (Tables 1, 2, 3)](#51-functional-requirements)
    - [5.2 Non-Functional Requirements (7 Core Quality Attributes)](#52-non-functional-requirements)
    - [5.3 Business Requirements (6 Enterprise Pillars)](#53-business-requirements)
    - [5.4 Business Rules (7 Operational Integrity Rules)](#54-business-rules)
    - [5.5 User Requirements](#55-user-requirements)
    - [5.6 External Interfaces](#56-external-interfaces)
    - [5.7 Physical Requirements](#57-physical-requirements)
    - [5.8 Development Constraints](#58-development-constraints)
  - [6. Design Specifications](#6-design-specifications)
    - [6.1 Wireframes & Structural UI Element Tables (Figures 1–14 & Tables 4–17)](#61-wireframes--structural-ui-element-tables)
    - [6.2 Use Cases with Two-Column Flow (Tables 18–26)](#62-use-cases-with-two-column-flow)
    - [6.3 User Stories (20 Stories Across 3 User Roles)](#63-user-stories)
    - [6.4 Storyboards (Figures 15, 16, 17)](#64-storyboards)
    - [6.5 Academic & Industry References](#65-academic--industry-references)
- [PART II: MASTER WORKSPACE INVENTORY & SYSTEM ARCHITECTURE](#part-ii-master-workspace-inventory--system-architecture)
  - [7. Complete Workspace File Audit & Directory Structure](#7-complete-workspace-file-audit--directory-structure)
  - [8. Backend Architectural Core (`app.py`, `rbac.py`, `migrations.py`)](#8-backend-architectural-core-apppy-rbacpy-migrationspy)
  - [9. Frontend Architecture & Design System](#9-frontend-architecture--design-system)
  - [10. Viewport Zoom Optimization & Zero-Scroll Compliance](#10-viewport-zoom-optimization--zero-scroll-compliance)
- [PART III: COMPLETE RELATIONAL DATABASE SPECIFICATION](#part-iii-complete-relational-database-specification)
  - [11. SQLite 3 Configuration & Entity-Relationship (ER) Diagram](#11-sqlite-3-configuration--entity-relationship-er-diagram)
  - [12. Complete DDL for All 13 Relational Tables & Entities](#12-complete-ddl-for-all-13-relational-tables--entities)
  - [13. Database Triggers & Referential Guards](#13-database-triggers--referential-guards)
  - [14. Schema Migrations Engine History (Versions 1 to 13)](#14-schema-migrations-engine-history-versions-1-to-13)
  - [15. Master Seed Data & Initial System Accounts](#15-master-seed-data--initial-system-accounts)
- [PART IV: EXHAUSTIVE REST API ENDPOINT DIRECTORY (50+ ROUTES)](#part-iv-exhaustive-rest-api-endpoint-directory-50-routes)
  - [16. Authentication & User Lifecycle Endpoints](#16-authentication--user-lifecycle-endpoints)
  - [17. Administrative Governance & Invitation Endpoints](#17-administrative-governance--invitation-endpoints)
  - [18. Teams Management Endpoints](#18-teams-management-endpoints)
  - [19. Players Registry Endpoints](#19-players-registry-endpoints)
  - [20. Tournaments, Series & Squad Endpoints](#20-tournaments-series--squad-endpoints)
  - [21. Real-Time Polling & Server-Sent Events](#21-real-time-polling--server-sent-events)
  - [22. System Diagnostics & Overview Endpoints](#22-system-diagnostics--overview-endpoints)
- [PART V: SERIES SQUAD DRAFTING & VIEWING ENGINE DEEP DIVE](#part-v-series-squad-drafting--viewing-engine-deep-dive)
  - [23. Manager Squad Selection Engine (`#squadSelectModal`)](#23-manager-squad-selection-engine-squadselectmodal)
  - [24. Public View Squad Engine (`#squadViewModal`) & Upgraded Squad Mix](#24-public-view-squad-engine-squadviewmodal--upgraded-squad-mix)
- [PART VI: SECURITY, RBAC & SESSION PIPELINE](#part-vi-security-rbac--session-pipeline)
  - [25. Multi-Tenant RBAC Permissions Matrix](#25-multi-tenant-rbac-permissions-matrix)
  - [26. Cryptographic Token & Session Pipeline](#26-cryptographic-token--session-pipeline)
- [PART VII: AUTOMATED TESTING & QUALITY ASSURANCE](#part-vii-automated-testing--quality-assurance)
  - [27. Pytest Automated RBAC Suite (17 Integration Tests)](#27-pytest-automated-rbac-suite-17-integration-tests)
  - [28. Playwright Headless Browser Verification Suite](#28-playwright-headless-browser-verification-suite)
- [PART VIII: OPERATIONS, MAINTENANCE & EVOLUTION LOG](#part-viii-operations-maintenance--evolution-log)
  - [29. Operations, Execution & Maintenance Quick Reference](#29-operations-execution--maintenance-quick-reference)
  - [30. Architectural Evolution & Decommissioning Log](#30-architectural-evolution--decommissioning-log)

---

# PART I: SOFTWARE REQUIREMENTS SPECIFICATION (ACADEMIC BLUEPRINT)

*(Strictly replicates and translates the 41-page academic SRS prototype from the Department of Computer Science, University of Engineering and Technology, Lahore).*

---

## 1. Cover Page Specification

```text
================================================================================
                               SEMESTER PROJECT
================================================================================

                    CRICKET TEAM & PLAYER REGISTRY SYSTEM
           (A Full-Stack Web Platform for Centralized Team Governance,
            Player Statistics Indexing, and Tournament Squad Drafting)

                                 Submitted by:
                Lead Architect (Student 1)  -  2024-CS-XXX
                UI/UX Engineer (Student 2)  -  2024-CS-YYY
                QA Specialist  (Student 3)  -  2024-CS-ZZZ

                                 Submitted to:
                             Mr. Zeeshan Ramzan

                         Department of Computer Science
                 University of Engineering and Technology, Lahore
                                  New Campus
================================================================================
```

---

## 2. Academic Table of Contents with Dotted Leaders

```text
List of Figures ----------------------------------------------------------- 4
List of Tables ------------------------------------------------------------ 4
Main Report Section ------------------------------------------------------- 5
  1. Abstract ------------------------------------------------------------- 5
  2. Introduction --------------------------------------------------------- 5
  3. Vision --------------------------------------------------------------- 6
  4. Problem Statement ---------------------------------------------------- 6
  5. Objectives ----------------------------------------------------------- 6
  6. Scope ---------------------------------------------------------------- 7
  7. Tools and Technology ------------------------------------------------- 8
  8. System Design -------------------------------------------------------- 8
  9. Related Work --------------------------------------------------------- 9
  10. Team Members & Individual Tasks ------------------------------------- 9
  11. Timeline ------------------------------------------------------------ 9
  12. Data Gathering Approach --------------------------------------------- 10
Requirements Section ------------------------------------------------------ 11
  1.1 Functional Requirements --------------------------------------------- 11
      Admin --------------------------------------------------------------- 11
      Team Manager -------------------------------------------------------- 11
      Fan / Public User --------------------------------------------------- 11
  1.2 Non-Functional Requirements ----------------------------------------- 12
      1. User Registration ------------------------------------------------ 12
      2. User Authentication ---------------------------------------------- 12
      3. Browse Teams & Player Registry ----------------------------------- 12
      4. View Team Rosters & Player Details ------------------------------- 12
      5. Squad Selection & Draft Validation ------------------------------- 12
      6. Squad Submission & Lockout Confirmation -------------------------- 12
      7. Logout Functionality --------------------------------------------- 13
  1.3 Business Requirements ----------------------------------------------- 14
      ● Centralized Cricket Information Management ------------------------ 14
      ● Public Team & Player Showcase ------------------------------------- 14
      ● Admin Control Panel & User Governance ----------------------------- 14
      ● Data Security and Referential Integrity --------------------------- 14
      ● Responsive and User-Friendly Interface ---------------------------- 14
      ● Maintainability and Architectural Scalability --------------------- 14
  1.4 Business Rules ------------------------------------------------------ 15
  1.5 User Requirements --------------------------------------------------- 15
  1.6 External Interface -------------------------------------------------- 16
  1.7 Physical Requirements ----------------------------------------------- 16
  1.8 Development Constraints --------------------------------------------- 16
Design Specifications ----------------------------------------------------- 17
  2.1 Wireframes ---------------------------------------------------------- 17
  2.2 Use Cases ----------------------------------------------------------- 31
  2.3 User Stories -------------------------------------------------------- 39
  2.4 Storyboards --------------------------------------------------------- 40
References ---------------------------------------------------------------- 41
```

---

## 3. List of Tables & Figures

### Index of Tables (26 Tables)
- `Table 1: Admin Functional Requirements` (p. 11)
- `Table 2: Team Manager Functional Requirements` (p. 11)
- `Table 3: Fan / Public User Functional Requirements` (p. 11)
- `Table 4: Home / Landing Wireframe Elements` (p. 17)
- `Table 5: Login Wireframe Elements` (p. 18)
- `Table 6: Fan Registration Wireframe Elements` (p. 19)
- `Table 7: Manager Token Registration Wireframe Elements` (p. 20)
- `Table 8: Teams Directory Wireframe Elements` (p. 21)
- `Table 9: Team Roster Wireframe Elements` (p. 22)
- `Table 10: Players Registry Wireframe Elements` (p. 23)
- `Table 11: Player Profile Modal Wireframe Elements` (p. 24)
- `Table 12: Series / Tournaments Page Wireframe Elements` (p. 25)
- `Table 13: Select Squad Modal Wireframe Elements` (p. 26)
- `Table 14: View Squad Modal Wireframe Elements` (p. 27)
- `Table 15: Admin Dashboard Wireframe Elements` (p. 28)
- `Table 16: Admin Player / Team Editor Wireframe Elements` (p. 29)
- `Table 17: Admin Series Management Wireframe Elements` (p. 30)
- `Table 18: System Authentication Use Case` (p. 31)
- `Table 19: User & Manager Registration Use Case` (p. 32)
- `Table 20: Browse Teams & Roster Exploration Use Case` (p. 33)
- `Table 21: Browse Players & View Detailed Stats Modal Use Case` (p. 34)
- `Table 22: Select, Draft & Validate Series Squad Use Case` (p. 35)
- `Table 23: Finalize & Submit Squad Roster Use Case` (p. 36)
- `Table 24: View Series Squad Composition & Mix Use Case` (p. 37)
- `Table 25: Admin Invitation Tokens Use Case` (p. 38)
- `Table 26: Admin Series Management Use Case` (p. 38)

### Index of Figures (17 Figures)
- `Figure 1: Home / Landing Wireframe` (p. 17)
- `Figure 2: Login Wireframe` (p. 18)
- `Figure 3: Fan Registration Wireframe` (p. 19)
- `Figure 4: Manager Registration Wireframe` (p. 20)
- `Figure 5: Teams Directory Wireframe` (p. 21)
- `Figure 6: Team Roster Wireframe` (p. 22)
- `Figure 7: Players Registry Wireframe` (p. 23)
- `Figure 8: Player Profile Modal Wireframe` (p. 24)
- `Figure 9: Series / Tournaments Wireframe` (p. 25)
- `Figure 10: Select Squad Modal Wireframe` (p. 26)
- `Figure 11: View Squad Modal Wireframe (Upgraded Squad Mix)` (p. 27)
- `Figure 12: Admin Dashboard Wireframe` (p. 28)
- `Figure 13: Admin Player / Team Editor Wireframe` (p. 29)
- `Figure 14: Admin Series Management Wireframe` (p. 30)
- `Figure 15: Storyboard as Admin` (p. 40)
- `Figure 16: Storyboard as Team Manager` (p. 40)
- `Figure 17: Storyboard as Fan` (p. 40)

---

## 4. Main Report Section

### 4.1 Abstract
The **Cricket Team & Player Registry System** is an enterprise-grade full-stack web application developed using **Python (Flask)** and **SQLite 3** to automate and govern team administration, player statistical indexing, and tournament squad selections. The system supports three user roles: **Administrators**, **Team Managers**, and **Fans**. Fans can freely browse international teams, view positional rosters, search players with live filtering, review career metrics in interactive modals, and inspect series squads with role-composition analytics. Team Managers authenticate securely to draft, validate, and finalize tournament squads under strict regulatory constraints (11–25 players, mandatory wicketkeeper). Administrators govern system users, issue cryptographic manager invitations, and schedule tournaments. Backed by an ACID-compliant relational SQLite database in WAL mode with automated schema migrations, the platform guarantees high-speed read concurrency, strict referential integrity, and comprehensive auditability.

### 4.2 Introduction
Traditional cricket administration relies on fragmented spreadsheets and manual communication, resulting in data conflicts, duplicate player entries, illegal squad sizes, and delayed public dissemination. The Cricket Team & Player Registry System eliminates these inefficiencies via three unified modules:
- **Fan / Public Module:** Unrestricted access to teams, rosters, player search, statistics modals, and finalized tournament squads with visual role-balance metrics.
- **Team Manager Module:** Authenticated access allowing managers to draft players for active series from their national pool, save progress as drafts, and submit locked squads prior to deadlines.
- **Admin Governance Module:** Full administrative authority to onboard managers via single-use invitation tokens, manage teams and players, schedule series, and track submission progress.

### 4.3 Vision
To modernize international and domestic cricket administration by delivering an intuitive, reliable, and secure web platform that simplifies squad drafting for team managers while providing fans with transparent, real-time access to official team rosters and player statistics.

### 4.4 Problem Statement
*How can cricket tournament organizers and team authorities eliminate manual data handling errors, guarantee adherence to regulatory squad selection constraints, and deliver an interactive, secure, and responsive web portal for both officials and fans?*

### 4.5 Objectives
- **User-Friendly Interface:** Responsive dark-mode interface functioning without horizontal clipping or modal scrollbars across standard desktop and laptop viewports (tested at 100% and 90% zoom).
- **Automated Player & Team Registry:** Authoritative database cataloging player career disciplines, batting/bowling statistics, ICC rankings, and national team profiles.
- **Role-Based Access Control (RBAC):** Cryptographically enforced permission tiers distinguishing Admin, Team Manager, Fan, and Guest.
- **Regulatory Squad Drafting Engine:** Automated enforcement of squad selection rules (11–25 player capacity, minimum 1 wicketkeeper, national player ownership).
- **Squad Submission & Lockout Governance:** Atomic draft saving and permanent submission locking that prevents post-deadline modifications.
- **Cryptographic Manager Invitation System:** Secure onboarding requiring single-use administrative tokens linked to verified official emails.
- **Database Integrity & Auditability:** Relational SQLite schema with Write-Ahead Logging (WAL), foreign keys, automated migration versioning, and change logging.

### 4.6 Scope
- **In-Scope:** Public discovery of teams, rosters, and player statistics; live tournament overview; manager squad selection and submission lockout; administrative user, series, and player CRUD; responsive layout at 100% and 90% zoom.
- **Explicit Out-of-Scope:** Live ball-by-ball scoring, financial ticketing/e-commerce, and paid external API dependencies (system is self-contained).

### 4.7 Tools and Technology
- **Backend Runtime:** Python 3.10+ / Flask 3.x WSGI server.
- **Database Architecture:** SQLite 3 in Write-Ahead Logging (`WAL`) mode with foreign key enforcement and automated migration engine (`migrations.py`).
- **Frontend Stack:** Semantic HTML5, CSS3 Custom Properties (CSS variables), modern ES6+ JavaScript. Zero-build vanilla architecture (no Webpack or Babel required).
- **Testing & Verification:** `pytest` (API unit/integration tests), `Playwright` / Chromium (Automated headless zoom and viewport tests), Visual Studio Code, Mermaid.js.

### 4.8 System Design
```mermaid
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
```

### 4.9 Related Work
- **ESPNcricinfo:** Global archive and live scoring platform, but cluttered with display ads, lacks manager drafting workflows, and provides no regulatory squad lockout engine.
- **ICC Official Website:** High-quality rankings and fixtures, but operates as a static content portal rather than an operational team registry and administrative tool.
- **CricHeroes / Cricbuzz:** Grass-roots scoring apps lacking formal cryptographic manager onboarding, role-composition analytics, and strict academic-standard regulatory constraints.

### 4.10 Team Members & Individual Tasks
| Name | Registration No. | Assigned Tasks & Contributions |
|---|---|---|
| **Student 1** (Lead Architect) | `2024-CS-XXX` | Backend Flask API, SQLite Schema Migrations, RBAC Security, Use Cases 1–5, Admin Module |
| **Student 2** (UI/UX Engineer) | `2024-CS-YYY` | Frontend Templates (HTML5/CSS3), Responsive Layouts (90%/100% Zoom), Wireframes 1–14, Storyboards |
| **Student 3** (QA & Requirements) | `2024-CS-ZZZ` | Functional & Non-Functional Requirements, Squad Validation Engine, Use Cases 6–9, Playwright E2E Verification |

### 4.11 Project Timeline
| Phase | Description | Duration | Member Involved | Deliverable |
|---|---|---|---|---|
| **Week 1** | Project Scope, Requirements Gathering & System Vision | 1 Week | All Members | Problem Statement, Scope Document |
| **Week 2** | Domain Modeling & Relational Schema Design | 1 Week | Student 1 | SQLite DB Schema, ER Diagram |
| **Week 3** | Authentication, Sessions & RBAC Engine | 1 Week | Student 1 & 3 | Login, Signup, Token Invitation API |
| **Week 4** | UI Wireframing & Responsive CSS Architecture | 1 Week | Student 2 | Wireframes, Design Tokens, Grid Layouts |
| **Week 5** | Team Directory, Roster & Player Registry Views | 1 Week | Student 2 & 1 | `teams.html`, `roster.html`, `players.html` |
| **Week 6** | Tournament & Series Squad Drafting Engine | 1 Week | All Members | Select Squad Modal, Validation Engine |
| **Week 7** | View Squad Modal & Upgraded Squad Mix Meter | 1 Week | Student 2 & 3 | View Squad Window, Metric Visualizers |
| **Week 8** | Integration Testing, E2E Verification & SRS Finalization | 1 Week | All Members | 16/16 Passed Tests, 41-Page SRS Document |

### 4.12 Data Gathering Approach
- Real-world player demographic data, career metrics, and team metadata were compiled from official ICC publications.
- Data was ingested through structured Python migration and seed scripts (`seed_players.py`, `seed_data.py`), ensuring accurate player roles, dates of birth, and high-resolution portraits.
- The Admin Console provides ongoing CRUD capability with schema validations enforcing referential integrity.

---

## 5. Requirements Section

### 5.1 Functional Requirements

#### Table 1: Admin Functional Requirements
| Index | Requirement Statement |
|---|---|
| **FR-01-01** | The system shall allow an administrator to authenticate using email, password, and secure session validation. |
| **FR-01-02** | The system shall grant access to the protected Admin Console upon successful administrative authentication. |
| **FR-01-03** | The system shall allow the administrator to generate cryptographically random, single-use invitation tokens bound to specific teams for onboarding Team Managers. |
| **FR-01-04** | The system shall enable the administrator to add, update, and remove international teams with national emblems and coach details. |
| **FR-01-05** | The system shall enable the administrator to create, update, and manage player records, including roles and career metrics. |
| **FR-01-06** | The system shall allow the administrator to create international series, assign participating nations, and monitor squad submission statuses. |
| **FR-01-07** | The system shall allow the administrator to activate, revoke, or reassign user permissions across the registry. |
| **FR-01-08** | The system shall allow the administrator to terminate their session securely, invalidating the active session token. |

#### Table 2: Team Manager Functional Requirements
| Index | Requirement Statement |
|---|---|
| **FR-02-01** | The system shall allow prospective team managers to register an account using a valid, unused administrative invitation token. |
| **FR-02-02** | The system shall authenticate team managers and automatically bind their session permissions exclusively to their assigned national team. |
| **FR-02-03** | The system shall display active tournaments in which the manager's team is participating. |
| **FR-02-04** | The system shall present an interactive Squad Selector listing all registered national players available for selection. |
| **FR-02-05** | The system shall provide real-time visual counters showing total selected players, role breakdown, and wicketkeeper validation. |
| **FR-02-06** | The system shall allow managers to save partial selections as drafts (`draft` state in `SquadSubmission`). |
| **FR-02-07** | The system shall allow managers to submit and permanently lock the official series squad once it satisfies all regulatory constraints. |
| **FR-02-08** | The system shall lock squad modifications once a submission has been finalized or the deadline has elapsed. |

#### Table 3: Fan / Public User Functional Requirements
| Index | Requirement Statement |
|---|---|
| **FR-03-01** | The system shall allow public visitors to register a Fan account using an email address, password, and display name. |
| **FR-03-02** | The system shall allow fans to browse all registered international cricket teams and inspect their official profiles. |
| **FR-03-03** | The system shall allow fans to view the complete roster of any team, organized by playing role categories. |
| **FR-03-04** | The system shall allow fans to search and filter the global player registry by name, playing role, and national team. |
| **FR-03-05** | The system shall allow fans to open an interactive modal displaying detailed player performance statistics and biographical metrics. |
| **FR-03-06** | The system shall allow fans to view official series squads and examine squad strength scores and segmented role-distribution bars. |

---

### 5.2 Non-Functional Requirements

1. **User Registration:**
   The system shall provide responsive registration interfaces for Fans (standard open registration) and Team Managers (token-gated registration). Validation shall prevent duplicate email registrations (case-insensitive) and reject malformed input with clear, accessible inline messaging.

2. **User Authentication:**
   User credentials shall be authenticated against cryptographically hashed passwords using PBKDF2/SHA-256. Upon login, the system shall generate an unguessable 64-character hex session token stored in SQLite with an explicit expiration timestamp, preventing credential replay attacks.

3. **Browse Teams & Player Registry:**
   The system shall display international team cards and player registries within a high-performance grid layout. Search operations and role-filter selections shall execute client-side in under 50 milliseconds without requiring full-page browser refreshes.

4. **View Team Rosters & Player Details:**
   Team roster pages shall render segmented role groupings (Batsmen, Bowlers, All-Rounders, Wicketkeepers) with zero layout shifting. Clicking any player card shall summon an interactive profile modal populated dynamically via JSON fetch in under 150 milliseconds.

5. **Squad Selection & Draft Validation:**
   The squad selection interface shall provide immediate, reactive client-side feedback. The interface shall visually enforce that a submitted squad contains no fewer than 11 and no more than 25 players, and includes at least 1 designated Wicketkeeper, blocking the submission CTA until all rules are met.

6. **Squad Submission & Lockout Confirmation:**
   Formal squad submissions shall execute as an atomic database transaction. Once submitted, the team's submission status shall immediately update to `final`, preventing further alterations and displaying an explicit lock badge across both manager and fan views.

7. **Logout Functionality:**
   The system shall allow authenticated users across all roles to log out securely from any screen. Executing logout shall invalidate the active server-side session token in SQLite and clear the client session cookie, redirecting the user to the public landing page.

---

### 5.3 Business Requirements

- **● Centralized Cricket Information Management:**
  The system must provide an authoritative, singular database repository for international cricket teams, player profiles, and tournament squad rosters, eliminating redundant spreadsheets and conflicting records.

- **● Public Team & Player Showcase:**
  The system must present team profiles, player achievements, and official series squads in an aesthetically pleasing, responsive dark-mode theme that engages cricket fans and journalists.

- **● Admin Control Panel & User Governance:**
  The system must provide an administrative portal that allows cricket board administrators to govern user access, issue single-use manager invitations, configure tournaments, and inspect live submission progress without technical database manipulation.

- **● Data Security, Role Integrity, and Squad Validation:**
  The system must ensure that only authorized team managers can select rosters for their respective nations, and enforce strict automated validation so that incomplete or illegal squads cannot be officially submitted.

- **● Responsive and User-Friendly Interface:**
  The system must deliver an accessible, modern user experience that adapts seamlessly to desktop, laptop (tested across 90% and 100% display zoom levels), and mobile viewports with zero horizontal scrolling or cut-off modals.

- **● Maintainability and Architectural Scalability:**
  The system must be constructed with modular Python route handlers, decoupled static assets, and automated database schema migrations, ensuring straightforward scalability for multi-format leagues and domestic tournaments.

---

### 5.4 Business Rules

1. **Manager Authorization Rule:** Only authenticated users holding the `manager` role and possessing an active assignment to a specific `teamName` can access the squad selection interface for that team.
2. **Administrative Exclusivity Rule:** Only users holding the `admin` role are authorized to generate manager invitations, create tournaments, assign competing nations, or alter system configurations.
3. **Squad Composition Constraints:** An officially submitted tournament squad must satisfy two strict criteria:
   - Total player count must be between 11 (minimum) and 25 (maximum).
   - The selected roster must contain at least 1 designated `Wicket-Keeper`.
4. **Squad Lockout Rule:** Once a manager clicks "Submit & Lock Squad" (or the administrative tournament deadline passes), the squad state shifts from `draft` to `final` and cannot be modified without explicit administrative unlocking.
5. **Public Access Boundary:** Unauthenticated visitors (Guests) and registered Fans have read-only access to published teams, player registries, and finalized tournament squads.
6. **Unique National Binding:** A Team Manager account can only be bound to exactly one national team at any given time.
7. **Referential Integrity Rule:** Deleting or deactivating a team or player cascades appropriately, removing associated pending draft memberships while preserving past audit records.

---

### 5.5 User Requirements

- **Fan / Public User:**
  - View the directory of international teams, their logos, coaching staff, and win/loss records.
  - Access complete team rosters organized cleanly by player specialization.
  - Search and filter players across the global registry with instantaneous query matching.
  - Open detailed player profile modals to evaluate batting averages, bowling economy, and ICC rankings.
  - Inspect finalized series squads featuring the upgraded Squad Mix analytics bar.
- **Team Manager:**
  - Onboard securely via an administrative invitation token.
  - Access a dedicated squad drafting interface displaying the full national player pool.
  - Select/deselect players with immediate counter feedback against tournament constraints.
  - Save progress as a draft and review squad balance prior to locking.
  - Submit the final squad and receive official confirmation.
- **Administrator:**
  - Access the protected Admin Console via administrative credentials.
  - Issue cryptographically secure invitation tokens linked to official manager emails.
  - Add, edit, or archive teams and players with full CRUD support.
  - Create and schedule international tournaments, select competing nations, and enforce deadlines.
  - Review live submission matrices across all participating nations.

---

### 5.6 External Interfaces

- **User Interface (GUI):**
  A responsive Single-Page/Multi-Page hybrid application crafted using semantic HTML5, modern CSS3 (custom CSS custom properties, responsive flexbox/grid), and vanilla ES6+ JavaScript. Designed with a dark neon aesthetic that maintains optical balance, high contrast ratios, and clean modal geometry across both 100% and 90% browser zoom levels.
- **Database Interface:**
  Direct interaction with SQLite 3 through Python's standard `sqlite3` library, employing parameterized SQL queries to eliminate SQL injection vulnerabilities. Configured with `PRAGMA journal_mode = WAL` and foreign key enforcement.
- **Network / HTTP Interface:**
  RESTful HTTP/HTTPS endpoints exchanging JSON payloads for asynchronous operations (search filtering, squad drafting, modal data population) and serving server-rendered HTML views for core navigational routes.

---

### 5.7 Physical Requirements

- **Hardware:** Standard developer workstation or host server (Intel Core i3 / AMD Ryzen 3 or higher).
- **Memory (RAM):** Minimum 4 GB RAM (8 GB recommended for simultaneous automated Playwright testing).
- **Storage:** Minimum 500 MB free disk space for application files, player image assets, and SQLite database file.
- **Display Resolution:** Optimized for viewports from 1280x720 up to 1920x1080 and beyond, verified across 90% and 100% scaling factors.
- **Client Software:** Modern Chromium-based browser (Google Chrome, Microsoft Edge) or Mozilla Firefox.

---

### 5.8 Development Constraints

- **Local Relational Architecture:** The application is architected to run as a self-contained local web service using SQLite without requiring external managed cloud database servers.
- **Lightweight Dependency Footprint:** Implemented using standard Python libraries and Flask, avoiding heavy enterprise frameworks to ensure instant startup and straightforward grading execution.
- **Zero Third-Party Paid API Reliance:** All player statistics, team assets, and tournament structures are self-hosted, ensuring offline resilience.

---

## 6. Design Specifications

### 6.1 Wireframes & Structural UI Element Tables

#### Figure 1 & Table 4: Home / Landing Page
- **Figure 1: Home / Landing wire frame [1]**
- **Table 4: Home / Landing Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Top Navigation Brand Logo | Clicks to return to Landing Home | Clicks to return to Landing Home | Clicks to return to Landing Home |
  | **T2** | Navigation Link: Teams | Navigates to Teams Directory | Navigates to Teams Directory | Navigates to Teams Directory |
  | **T3** | Navigation Link: Players | Navigates to Players Registry | Navigates to Players Registry | Navigates to Players Registry |
  | **T4** | Navigation Link: Series | Navigates to Tournaments & Series | Navigates to Series Squads | Navigates to Series Overview |
  | **T5** | Auth CTAs (Login / Register) | Opens Login or Fan Signup | Opens Login / Manager Signup | Opens Admin Login |
  | **T6** | Hero Banner & Action Buttons | Explores Featured Teams | Jumps to Series Squad Selection | Accesses Admin Console |
  | **T7** | Footer & System Information | Views copyright and project details | Views copyright and project details | Views copyright and project details |

#### Figure 2 & Table 5: Login Screen
- **Figure 2: Login wire frame [2]**
- **Table 5: Login Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Email Input Field | Enters registered fan email | Enters manager email | Enters admin email |
  | **T2** | Password Input Field | Enters password | Enters password | Enters admin password |
  | **T3** | Submit / Login Button | Authenticates & redirects to Home | Authenticates & opens Series | Authenticates & opens Console |
  | **T4** | Registration Switch Link | Navigates to Fan Signup | Navigates to Token Registration | N/A (Admin seeded) |

#### Figure 3 & Table 6: Fan Registration Screen
- **Figure 3: Fan Registration wire frame [3]**
- **Table 6: Fan Registration Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Full Name Input | Enters fan display name | N/A | N/A |
  | **T2** | Email Address Input | Enters unique email address | N/A | N/A |
  | **T3** | Password & Confirm Input | Enters and verifies password | N/A | N/A |
  | **T4** | Create Account Button | Submits registration & logs in | N/A | N/A |
  | **T5** | Login Redirect Link | Navigates back to Login screen | N/A | N/A |

#### Figure 4 & Table 7: Manager Token Registration Screen
- **Figure 4: Manager Registration wire frame [4]**
- **Table 7: Manager Registration Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Invitation Token Input | N/A | Enters administrative invite token | N/A |
  | **T2** | Manager Name Input | N/A | Enters official full name | N/A |
  | **T3** | Email Address Input | N/A | Enters invited email address | N/A |
  | **T4** | Password Input | N/A | Sets account password | N/A |
  | **T5** | Complete Registration Button| N/A | Verifies token & binds team | N/A |

#### Figure 5 & Table 8: Teams Directory Page
- **Figure 5: Teams Directory wire frame [5]**
- **Table 8: Teams Directory Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Team Card Grid | Browses national team cards | Identifies assigned team | Audits registered teams |
  | **T2** | Team Emblem & Country Flag | Views national insignia | Views national insignia | Verifies team graphic asset |
  | **T3** | Team Details (Coach, Win/Loss)| Inspects coaching and records | Inspects team metadata | Edits team metadata |
  | **T4** | "View Roster" Action CTA | Jumps to full Team Roster page | Jumps to full Team Roster page | Manages roster members |

#### Figure 6 & Table 9: Team Roster Page
- **Figure 6: Team Roster wire frame [6]**
- **Table 9: Team Roster Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Team Hero Header & Stats | Views team summary & captain | Views team summary | Verifies roster completeness |
  | **T2** | Role Category Sections | Browses Batsmen/Bowlers/All/WK | Reviews player distribution | Audits role categorizations |
  | **T3** | Player Card Mini-Profiles | Clicks card to view modal stats | Evaluates player readiness | Edits player assignment |
  | **T4** | Back to Teams Navigation | Returns to Teams Directory | Returns to Teams Directory | Returns to Teams Directory |

#### Figure 7 & Table 10: Players Registry Page
- **Figure 7: Players Registry wire frame [7]**
- **Table 10: Players Registry Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Real-time Search Input | Searches players by name | Searches players for squad draft | Searches players to edit |
  | **T2** | Role Filter Pills | Filters by Batsman/Bowler/etc. | Filters pool by position needed | Filters players by role |
  | **T3** | Player Directory Cards | Clicks to open detailed modal | Checks player stats & role | Clicks to inspect/edit |
  | **T4** | Pagination / Count Counter | Views total cataloged players | Reviews pool size | Audits total active players |

#### Figure 8 & Table 11: Player Profile Modal
- **Figure 8: Player Profile Modal wire frame [8]**
- **Table 11: Player Profile Modal Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Player Portrait & Bio Header | Views photo, DOB, batting style | Reviews player bio details | Verifies image & bio data |
  | **T2** | Batting Career Metrics | Inspects Runs, Avg, Strike Rate| Analyzes batting suitability | Updates batting statistics |
  | **T3** | Bowling Career Metrics | Inspects Wickets, Economy, Avg | Analyzes bowling suitability | Updates bowling statistics |
  | **T4** | ICC Ranking Badge & Role Tag | Checks international ranking | Confirms positional role | Modifies ranking record |
  | **T5** | Modal Dismiss / Close Button | Closes modal overlay | Closes modal overlay | Closes modal overlay |

#### Figure 9 & Table 12: Series & Tournaments Page
- **Figure 9: Series / Tournaments wire frame [9]**
- **Table 12: Series Page Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Tournament Header Banner | Views series title & format | Views tournament deadlines | Edits tournament metadata |
  | **T2** | Competing Teams Matrix | Views competing nations | Identifies own team entry | Assigns participating teams |
  | **T3** | Squad Status Badge | Views submission status | Checks Draft/Final status | Monitors team submissions |
  | **T4** | "View Squad" Action CTA | Opens View Squad Modal | Inspects finalized squad | Reviews team roster |
  | **T5** | "Select Squad" Action CTA | N/A (Hidden for Fans) | Opens Squad Selector Modal | Can preview selection modal |

#### Figure 10 & Table 13: Select Squad Modal (Team Manager)
- **Figure 10: Select Squad Modal wire frame [10]**
- **Table 13: Select Squad Modal Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Modal Header & Deadline Info | N/A | Reads tournament rules | Reviews dialog settings |
  | **T2** | Available Player Pool Drawer | N/A | Selects/deselects team players | Audits national pool |
  | **T3** | Live Selection Counter Badge | N/A | Monitors counter (11-25 range) | Inspects validator logic |
  | **T4** | Wicketkeeper Validation Pill | N/A | Ensures >= 1 keeper is picked | Verifies rule enforcement |
  | **T5** | Save Draft Action CTA | N/A | Persists draft in database | Inspects draft state |
  | **T6** | Submit & Lock Squad CTA | N/A | Formally finalizes & locks squad| Unlocks squad if requested |

#### Figure 11 & Table 14: View Squad Modal (Upgraded Squad Mix)
- **Figure 11: View Squad Modal wire frame [11]**
- **Table 14: View Squad Modal Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Squad Roster Player Grid | Browses finalized 11-25 players | Reviews official roster | Verifies locked roster |
  | **T2** | Squad Strength Header Card | Evaluates overall squad rating | Evaluates team rating | Monitors squad balance |
  | **T3** | Segmented Role Meter Bar | Views 4-color proportion meter | Evaluates visual distribution | Audits role representation |
  | **T4** | Role Cards (Bat, Bowl, AR, WK)| Reads exact count & percentage | Analyzes bench depth | Verifies positional rules |
  | **T5** | Finalized Status Badge | Confirms official submission | Confirms locked status | Unlocks if necessary |

#### Figure 12 & Table 15: Admin Dashboard Wireframe
- **Figure 12: Admin Dashboard wire frame [12]**
- **Table 15: Admin Dashboard Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Metric Overview Cards | N/A | N/A | Views total teams, players, users |
  | **T2** | Generate Invite Token Panel | N/A | N/A | Creates manager invite tokens |
  | **T3** | User Accounts Management Table| N/A | N/A | Activates, edits, or revokes users|
  | **T4** | System Audit Log Viewer | N/A | N/A | Inspects chronological event logs|

#### Figure 13 & Table 16: Admin Player & Team Editor
- **Figure 13: Admin Player / Team Editor wire frame [13]**
- **Table 16: Admin Player / Team Editor Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Add / Edit Team Form | N/A | N/A | Enters team name, coach, logo |
  | **T2** | Add / Edit Player Form | N/A | N/A | Enters player stats, role, DOB |
  | **T3** | Image Asset Upload / Path | N/A | N/A | Configures portrait & flag paths |
  | **T4** | Delete / Archive Button | N/A | N/A | Removes records with safety check|

#### Figure 14 & Table 17: Admin Series Management
- **Figure 14: Admin Series Management wire frame [14]**
- **Table 17: Admin Series Management Elements**
  | Sr No. | Element | As Fan | As Team Manager | As Admin |
  |---|---|---|---|---|
  | **T1** | Create New Series Form | N/A | N/A | Enters series name, type, dates |
  | **T2** | Participating Teams Checkbox | N/A | N/A | Binds national teams to series |
  | **T3** | Submission Matrix Table | N/A | N/A | Audits Draft vs. Final submissions|
  | **T4** | Deadline & Lockout Controls | N/A | N/A | Enforces or extends deadlines |

---

### 6.2 Use Cases with Two-Column Flow

#### Table 18: System Authentication Use Case
| Field | Value / Description |
|---|---|
| **Name** | System Login |
| **Participating Actor** | Admin, Team Manager, Fan |
| **Goals** | Authenticate user credentials and establish a secure, role-governed session |
| **Triggers** | Actor navigates to `/login.html` and submits the authentication form |
| **Pre-conditions** | Actor has an active, unrevoked account registered in the database |
| **Post-conditions** | Secure session token generated; actor redirected to authorized view |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Actor enters email address and password. | 1. System validates presence of email and password fields. |
| 2. Actor clicks "Sign In" button. | 2. System queries `users` table for matching email. |
| | 3. System verifies password against cryptographic hash. |
| | 4. System checks account status is `active`. |
| | 5. System generates session token in `sessions` table. |
| | 6. System routes actor: Admin → Console, Manager → Series, Fan → Home. |
| **Alternative Flow** | If Manager account is bound to a team, system pre-caches team identifier. |
| **Exceptions** | Invalid credentials → System displays "Invalid email or password" error banner. Account revoked → System displays "Account suspended. Contact administrator." |
| **Qualities** | Fast execution (< 100ms), secure password hashing (PBKDF2), zero plaintext exposure. |

#### Table 19: User & Manager Registration Use Case
| Field | Value / Description |
|---|---|
| **Name** | Register Account (Fan Self-Registration & Manager Token Onboarding) |
| **Participating Actor** | Fan, Team Manager |
| **Goals** | Create a new user account with appropriate RBAC permissions |
| **Triggers** | Actor opens registration page (`signup.html` or `register-manager.html`) |
| **Pre-conditions** | For Managers: must possess an active, unexpired administrative invitation token |
| **Post-conditions** | New user record created in `users` table; token marked as `used` (for managers) |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Actor accesses registration form. | 1. System renders registration fields. |
| 2. (Manager) Enters token, name, email, password. | 2. System validates invitation token in `invitations` table. |
| 3. (Fan) Enters name, email, password. | 3. System ensures email is not already registered. |
| 4. Actor clicks "Create Account". | 4. System hashes password and inserts new record in `users`. |
| | 5. System binds Manager record to assigned `teamName`. |
| | 6. System generates active session and logs in the actor. |
| **Alternative Flow** | None |
| **Exceptions** | Expired or invalid token → System displays "Invalid or expired invitation token". Email exists → System displays "An account with this email already exists." |
| **Qualities** | Token tamper-proofing, instant validation, responsive layout. |

#### Table 20: Browse Teams & Roster Exploration Use Case
| Field | Value / Description |
|---|---|
| **Name** | Browse Teams & Team Rosters |
| **Participating Actor** | Fan, Team Manager, Admin |
| **Goals** | View international cricket teams and inspect full squad rosters by role |
| **Triggers** | Actor clicks "Teams" navigation link or selects "View Roster" on a team card |
| **Pre-conditions** | Teams and player records exist in the database |
| **Post-conditions** | Team roster page rendered with categorized player groupings |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Actor navigates to Teams Directory. | 1. System retrieves teams from `Team` table and renders cards. |
| 2. Actor clicks "View Roster" on a team. | 2. System fetches all players where `teamName` matches. |
| | 3. System groups players into Batsmen, Bowlers, All-Rounders, Wicketkeepers. |
| | 4. System renders categorized roster view with photos and player summaries. |
| **Alternative Flow** | Actor uses browser back button to return to directory without state loss. |
| **Exceptions** | Team has no registered players → System renders empty roster placeholder banner. |
| **Qualities** | High-contrast visual cards, responsive grid, zero layout jump. |

#### Table 21: Browse Players & View Detailed Stats Modal Use Case
| Field | Value / Description |
|---|---|
| **Name** | Browse Players & View Player Modal |
| **Participating Actor** | Fan, Team Manager, Admin |
| **Goals** | Search global players and open detailed career statistical modal |
| **Triggers** | Actor types in search box, clicks role filter, or clicks a player card |
| **Pre-conditions** | Player records exist in database |
| **Post-conditions** | Player profile modal opens over the current view with career metrics |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Actor visits Player Registry. | 1. System displays player card grid and filter toolbar. |
| 2. Actor types query or clicks role pill. | 2. System filters displayed cards client-side in real time (< 50ms). |
| 3. Actor clicks on a player card. | 3. System queries player data and opens `#playerModal`. |
| | 4. System displays photo, DOB, batting/bowling stats, and ICC rank. |
| 4. Actor clicks modal close button or backdrop. | 5. System closes modal and restores focus. |
| **Alternative Flow** | Actor presses `Escape` key to dismiss modal. |
| **Exceptions** | Player image missing → System automatically falls back to default avatar. |
| **Qualities** | Smooth CSS transition, no page reload, full keyboard accessibility. |

#### Table 22: Select, Draft & Validate Series Squad Use Case
| Field | Value / Description |
|---|---|
| **Name** | Select & Draft Series Squad |
| **Participating Actor** | Team Manager |
| **Goals** | Select national players for an active series and validate squad rules |
| **Triggers** | Team Manager clicks "Select Squad" on their team in `/series.html` |
| **Pre-conditions** | Manager is logged in; team is assigned to series; status is not `final` |
| **Post-conditions** | Squad selection updated and saved in `SeriesSquadPlayers` as `draft` |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Manager clicks "Select Squad". | 1. System loads team players and opens `#squadSelectModal`. |
| 2. Manager clicks player checkboxes to pick squad. | 2. System updates live selected counter and role distribution. |
| | 3. System checks minimum 11, maximum 25 players rule. |
| | 4. System checks minimum 1 wicketkeeper rule. |
| 3. Manager clicks "Save Draft". | 5. System persists selected IDs into `SeriesSquadPlayers`. |
| | 6. System sets `SquadSubmission` status to `draft`. |
| | 7. System displays success confirmation toast. |
| **Alternative Flow** | Manager deselects players; counters adjust instantaneously. |
| **Exceptions** | More than 25 players selected → System displays warning and disables extra picks. |
| **Qualities** | Instantaneous reactive UI, zero lag, reliable draft persistence. |

#### Table 23: Finalize & Submit Squad Roster Use Case
| Field | Value / Description |
|---|---|
| **Name** | Finalize & Submit Squad Roster |
| **Participating Actor** | Team Manager |
| **Goals** | Formally lock and finalize the tournament squad submission |
| **Triggers** | Manager clicks "Submit & Lock Squad" button |
| **Pre-conditions** | Squad contains between 11 and 25 players and includes at least 1 Wicketkeeper |
| **Post-conditions** | Squad status set to `final`; locked from further editing |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Manager completes valid squad selection. | 1. System verifies all validation checks pass (11-25 count, 1+ keeper). |
| 2. Manager clicks "Submit & Lock Squad". | 2. System prompts with confirmation dialog. |
| 3. Manager confirms submission. | 3. System initiates atomic database transaction. |
| | 4. System updates `SquadSubmission` status to `final`. |
| | 5. System records timestamp in `finalizedAt`. |
| | 6. System closes modal and updates series card with "Final" badge. |
| **Alternative Flow** | None |
| **Exceptions** | Submission attempted with < 11 players or 0 keepers → System blocks submission and displays specific validation errors. |
| **Qualities** | ACID transaction safety, unambiguous confirmation, immutable lockout. |

#### Table 24: View Series Squad Composition & Mix Use Case
| Field | Value / Description |
|---|---|
| **Name** | View Series Squad & Composition Mix |
| **Participating Actor** | Fan, Team Manager, Admin |
| **Goals** | Inspect finalized tournament squad roster and role distribution metrics |
| **Triggers** | Actor clicks "View Squad" on any participating team card |
| **Pre-conditions** | Series and participating team exist |
| **Post-conditions** | View Squad Modal opens displaying roster and upgraded Squad Mix visualizer |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Actor clicks "View Squad". | 1. System queries `SeriesSquadPlayers` for target team and series. |
| | 2. System computes role counts (Batsman, Bowler, All-Rounder, Wicketkeeper). |
| | 3. System calculates overall Squad Strength score and role percentages. |
| | 4. System opens `#squadViewModal`. |
| | 5. System renders roster grid and Upgraded Squad Mix meter. |
| 2. Actor inspects metrics and player cards. | 6. System displays segmented bar and 4 detailed role cards. |
| 3. Actor clicks close button. | 7. System dismisses modal. |
| **Alternative Flow** | Squad is empty / pending → System displays empty squad notice and 0% meters. |
| **Exceptions** | None |
| **Qualities** | Zero modal scroll at 100% and 90% zoom, balanced layout, high-contrast colors. |

#### Table 25: Admin Invitation Tokens Use Case
| Field | Value / Description |
|---|---|
| **Name** | Generate Manager Invitation Token |
| **Participating Actor** | Admin |
| **Goals** | Provision an onboarding invitation token bound to a specific team |
| **Triggers** | Admin enters manager email, selects team, and clicks "Generate Token" |
| **Pre-conditions** | Admin is authenticated; team exists in `Team` table |
| **Post-conditions** | Token record stored in `invitations` table with expiration timestamp |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Admin navigates to Invite Panel. | 1. System renders team selection dropdown. |
| 2. Admin selects team and enters manager email. | 2. System validates email address. |
| 3. Admin clicks "Generate Token". | 3. System creates 32-byte secure token and stores hash. |
| | 4. System displays invitation link and token string to copy. |
| **Alternative Flow** | Admin can revoke unused tokens at any time. |
| **Exceptions** | Team already has an active manager → System prompts admin with replacement warning. |
| **Qualities** | Cryptographic token randomness, audit log tracking. |

#### Table 26: Admin Series Management Use Case
| Field | Value / Description |
|---|---|
| **Name** | Create Series & Assign Competing Teams |
| **Participating Actor** | Admin |
| **Goals** | Establish an official international series and link national teams |
| **Triggers** | Admin fills series creation form in Admin Console |
| **Pre-conditions** | Admin is authenticated |
| **Post-conditions** | New series inserted into `Series` table; team links added to `SeriesTeams` |
| **Basic Flow** | |
| **Actor** | **System** |
| 1. Admin opens Series Creator. | 1. System loads all available national teams. |
| 2. Admin inputs series title, format, dates. | 2. System validates date ranges and title uniqueness. |
| 3. Admin selects participating teams. | 3. System writes series record into `Series`. |
| 4. Admin clicks "Create Series". | 4. System populates `SeriesTeams` and initializes `SquadSubmission`. |
| | 5. System displays success alert and updates series table. |
| **Alternative Flow** | None |
| **Exceptions** | Less than 2 teams selected → System alerts admin that at least 2 teams are required. |
| **Qualities** | Transactional integrity, immediate calendar update. |

---

### 6.3 User Stories

#### Administrator User Stories
1. **US-ADM-01:** As an Admin, I want to authenticate securely using my credentials so that I can access the central management console.
2. **US-ADM-02:** As an Admin, I want to generate unique invitation tokens for Team Managers so that only verified representatives can manage national squads.
3. **US-ADM-03:** As an Admin, I want to add, edit, and archive international teams so that the registry remains accurate.
4. **US-ADM-04:** As an Admin, I want to manage player biographical and statistical profiles so that performance data is reliable.
5. **US-ADM-05:** As an Admin, I want to create international tournaments and assign competing nations so that squads can be drafted.
6. **US-ADM-06:** As an Admin, I want to monitor real-time squad submission statuses so that I can enforce tournament deadlines.
7. **US-ADM-07:** As an Admin, I want to review system audit logs so that all administrative actions are traceable.

#### Team Manager User Stories
1. **US-MGR-01:** As a Team Manager, I want to register using my invitation token so that my account is automatically bound to my national team.
2. **US-MGR-02:** As a Team Manager, I want to view active tournaments my team is competing in so that I know where squads are required.
3. **US-MGR-03:** As a Team Manager, I want to browse my full national player pool so that I can evaluate available talent.
4. **US-MGR-04:** As a Team Manager, I want live visual validation counters so that I know my draft satisfies the 11–25 player and wicketkeeper rules.
5. **US-MGR-05:** As a Team Manager, I want to save draft squads during deliberation so that my selections are not lost.
6. **US-MGR-06:** As a Team Manager, I want to formally submit and lock my squad so that our official entry is locked before the deadline.
7. **US-MGR-07:** As a Team Manager, I want to inspect our finalized squad mix analytics so that I can evaluate team balance.

#### Fan / Public User Stories
1. **US-FAN-01:** As a Fan, I want to browse international cricket teams and view their flags, coaches, and win/loss records.
2. **US-FAN-02:** As a Fan, I want to explore detailed team rosters grouped by player role so that I can understand team structure.
3. **US-FAN-03:** As a Fan, I want to search players by name and filter by position so that I can quickly find specific cricketers.
4. **US-FAN-04:** As a Fan, I want to open player profile modals so that I can inspect detailed batting and bowling career statistics.
5. **US-FAN-05:** As a Fan, I want to view active tournaments and inspect official squads with Squad Mix distribution bars.
6. **US-FAN-06:** As a Fan, I want a smooth, responsive dark theme that displays without clipping on my laptop display.

---

### 6.4 Storyboards

#### Figure 15: Storyboard as Admin
```mermaid
flowchart TD
    A[Landing Page] -->|Click Admin Login| B[Login Screen]
    B -->|Authenticate as Admin| C[Admin Console Dashboard]
    C -->|Generate Invite| D[Invite Manager Panel]
    D -->|Issue Token| C
    C -->|Manage Series| E[Series Creator & Matrix]
    E -->|Create Tournament & Assign Teams| C
    C -->|Manage Teams & Players| F[CRUD Player / Team Forms]
    F -->|Save Records| C
    C -->|Review Logs| G[Audit Trail Viewer]
    C -->|Click Logout| A
```

#### Figure 16: Storyboard as Team Manager
```mermaid
flowchart TD
    M1[Receive Invite Token] -->|Open Manager Registration| M2[Token Registration Screen]
    M2 -->|Submit Valid Token| M3[Manager Authenticated Session]
    M3 -->|Navigate to Series Page| M4[Series & Tournaments View]
    M4 -->|Click 'Select Squad'| M5[Select Squad Modal]
    M5 -->|Draft 11-25 Players + Keeper| M6{Constraint Check}
    M6 -- "Incomplete / Invalid" --> M5
    M6 -- "Valid Draft" --> M7[Save Draft]
    M7 --> M5
    M6 -- "Ready to Lock" --> M8[Submit & Lock Squad]
    M8 --> M9[Locked Status Badge Displayed]
    M9 -->|Click 'View Squad'| M10[View Squad Modal with Squad Mix]
    M10 -->|Click Logout| M11[Landing Page]
```

#### Figure 17: Storyboard as Fan
```mermaid
flowchart TD
    F1[Landing Page] -->|Browse Teams| F2[Teams Directory]
    F2 -->|Click 'View Roster'| F3[Team Roster Page by Roles]
    F1 -->|Browse Players| F4[Global Player Registry]
    F4 -->|Search / Filter by Role| F5[Filtered Player Cards]
    F5 -->|Click Player Card| F6[Player Profile Modal with Stats]
    F6 -->|Close Modal| F4
    F1 -->|Browse Series| F7[Series & Tournaments Page]
    F7 -->|Click 'View Squad'| F8[View Squad Modal with Squad Mix]
    F8 -->|Inspect Squad Strength & Mix| F7
```

---

### 6.5 Academic & Industry References
1. **IEEE Computer Society.** (1998). *IEEE Recommended Practice for Software Requirements Specifications (IEEE Std 830-1998)*. Institute of Electrical and Electronics Engineers, New York.
2. **International Cricket Council (ICC).** (2024). *Standard Playing Conditions and Tournament Squad Regulations*. ICC Media Publications, Dubai, UAE.
3. **Grinberg, M.** (2018). *Flask Web Development: Developing Web Applications with Python (2nd ed.)*. O'Reilly Media, Sebastopol, CA.
4. **Owens, M., & Allen, G.** (2010). *The Definitive Guide to SQLite (2nd ed.)*. Apress, New York.
5. **Sommerville, I.** (2016). *Software Engineering (10th ed.)*. Pearson Education, London, UK.
6. **Beken, B., Temel, M. M., & Abduloğlu, Ö.** (2024). *Design and Implementation of a Tailored Dealer Management System for the Automotive Industry*. European Journal of Research and Development, 4(1), 85–94.
7. **Singh, V., Gautam, S., & Prajapati, S.** (2021). *Car and Bike Showroom Management System Using Web Application*. International Journal of Creative Research Thoughts (IJCRT), 9(4), 112–119.

---

# PART II: MASTER WORKSPACE INVENTORY & SYSTEM ARCHITECTURE

## 7. Complete Workspace File Audit & Directory Structure

```
c:\Users\E-TIME\Cricket Team & Player Registry\
├── app.py                      # Flask WSGI core server (50+ REST endpoints, routing, sessions)
├── migrations.py               # Schema version runner (v1 to v13)
├── rbac.py                     # Security middleware, session guards, token verification
├── cricket_stats.db            # SQLite 3 persistent database (WAL mode)
├── requirements.txt            # Python dependencies (Flask, werkzeug, pytest)
├── Start_App.bat               # Windows batch launcher (runs on port 5001)
│
├── HTML Views:
│   ├── landing.html            # Public landing showcase & contact modal
│   ├── index.html              # Authenticated user dashboard & registry overview
│   ├── login.html              # Multi-role authentication interface
│   ├── signup.html             # Fan self-registration interface
│   ├── register-manager.html   # Token-gated Team Manager onboarding interface
│   ├── teams.html              # Teams Directory card grid
│   ├── roster.html             # Dedicated national team roster segmented by roles
│   ├── players.html            # Global player registry with live search & modal
│   ├── series.html             # Tournaments & series overview with squad modals
│   ├── admin.html              # Admin Console dashboard & management center
│   └── profile.html            # User account settings & password modification
│
├── Cascading Style Sheets (CSS):
│   ├── app.css                 # Master design system (3,400+ lines): tokens, modals, squad mix
│   ├── navbar.css              # Glassmorphic capsule navbar & mobile drawer
│   ├── login.css               # Split-card authentication styling
│   └── cricket_anim.css        # Interactive visual animations & motion styling
│
├── Client-Side Controllers (ES6+ JS):
│   ├── navbar.js               # Universal capsule navigation & active state manager
│   ├── shell.js                # Global session guard, token validation, toast notifications
│   ├── logic.js                # Dashboard overview controller
│   ├── teams.js                # Teams directory controller & rendering engine
│   ├── roster.js               # Team roster controller with positional role grouping
│   ├── players.js              # Player registry search, filter, and modal controller
│   ├── series.js               # Series page controller, Select Squad & View Squad modals
│   ├── login.js                # Authentication form handler & role-based routing
│   ├── signup.js               # Fan registration form handler
│   └── auth.js                 # Authentication helper utilities
│
├── Static Media & Graphics:
│   ├── dummy.png               # Default fallback player avatar
│   ├── batsman.png             # Batsman silhouette asset
│   ├── stadium_bg.png          # High-resolution landing hero background
│   ├── stadium-motion.png      # Motion visual graphic
│   ├── images/
│   │   ├── teams/              # Official crests for national cricket teams
│   │   ├── players/            # Official portrait photography for players
│   │   └── uploads/            # Dynamic administrator and user image uploads
│
├── Automated Test Harnesses:
│   ├── tests/
│   │   └── test_rbac_constraints.py # Pytest test suite (17 comprehensive test cases)
│   ├── scratch/                # Diagnostic scripts (Playwright zoom verification, modal checks)
│   └── _verify/                # Automated navigation regression test suite
```

### Complete File-by-File Audit Table

| File Path | Nature / Type | Structural Responsibility | Lines / Status |
|---|---|---|---|
| `app.py` | Python (Flask Backend) | Core web application server, RESTful API endpoints, static route handlers, session management, and image upload processing. | 1,800+ lines |
| `migrations.py` | Python (DB Engine) | Schema versioning runner managing progressive migrations (v1 to v13) with automated version table tracking. | 450+ lines |
| `rbac.py` | Python (Security Module)| Role-Based Access Control decorators, token generation, cryptographic hashing, and session validation helpers. | 220+ lines |
| `cricket_stats.db` | SQLite 3 Database | Primary relational persistent database operating in WAL mode. | 13 Tables, Schema v13 |
| `requirements.txt` | Python Config | Minimal dependency specification: `Flask`, `Werkzeug`, `pytest`. | Verified |
| `Start_App.bat` | Windows Batch Script | One-click Windows development server launcher binding to port 5001. | Active |
| `landing.html` | HTML View | Public landing portal with hero imagery, feature highlights, and interactive visitor contact modal. | Semantic HTML5 |
| `index.html` | HTML View | Authenticated user dashboard with registry overview cards and shortcut links. | Semantic HTML5 |
| `login.html` | HTML View | Multi-role authentication interface with split-panel layout. | Semantic HTML5 |
| `signup.html` | HTML View | Fan self-registration interface. | Semantic HTML5 |
| `register-manager.html`| HTML View | Cryptographic token-gated onboarding screen for authorized Team Managers. | Semantic HTML5 |
| `teams.html` | HTML View | International teams directory card grid. | Semantic HTML5 |
| `roster.html` | HTML View | Dedicated national team roster segmented into 4 positional role categories. | Semantic HTML5 |
| `players.html` | HTML View | Global player registry with real-time text search, role filter pills, and profile modals. | Semantic HTML5 |
| `series.html` | HTML View | Tournaments & series management view hosting Select Squad and View Squad modals. | Semantic HTML5 |
| `admin.html` | HTML View | Central administrative console for user provisioning, invitations, and series management. | Semantic HTML5 |
| `profile.html` | HTML View | User account settings, profile image upload, and password update interface. | Semantic HTML5 |
| `app.css` | Master CSS | 3,400+ lines defining design tokens, card grids, modal dialogs, and the Upgraded Squad Mix visualizer. | 3,400+ lines |
| `navbar.css` | Component CSS | Floating capsule navigation header and responsive mobile drawer styling. | Component CSS |
| `login.css` | Component CSS | Authentication split-card layout and form field styling. | Component CSS |
| `cricket_anim.css` | Animation CSS | Keyframe animations and motion styling. | Component CSS |
| `navbar.js` | ES6+ Script | Shared capsule navigation component dynamically adapting to user role. | ES6+ Script |
| `shell.js` | ES6+ Script | Global session guard, token synchronization, and toast notification engine. | ES6+ Script |
| `logic.js` | ES6+ Script | Dashboard analytics and overview controller. | ES6+ Script |
| `teams.js` | ES6+ Script | Teams directory data fetching, card rendering, and roster routing. | ES6+ Script |
| `roster.js` | ES6+ Script | Team roster page controller organizing athletes into positional groups. | ES6+ Script |
| `players.js` | ES6+ Script | Player registry controller with instantaneous search filtering and modal renderer. | ES6+ Script |
| `series.js` | ES6+ Script | Series page controller driving `#squadSelectModal`, `#squadViewModal`, and Squad Mix calculations. | ES6+ Script |
| `login.js` | ES6+ Script | Client-side login handler and role-based redirect dispatcher. | ES6+ Script |
| `signup.js` | ES6+ Script | Fan registration submission handler. | ES6+ Script |
| `tests/test_rbac_constraints.py`| Automated Tests | Comprehensive Pytest suite (17 test cases) verifying RBAC and squad rules. | 16 Passed, 1 Skipped |

---

## 8. Backend Architectural Core (`app.py`, `rbac.py`, `migrations.py`)

### 8.1 Flask WSGI Server Configuration
- Executes via Python 3 WSGI server bound to `0.0.0.0:5001`.
- Configured with `max_content_length = 5 * 1024 * 1024` (5MB maximum upload limit for portraits and flags).
- Custom JSON serialization encoding datetimes and row mappings cleanly.

### 8.2 Database Lifecycle & Context-Managed Connection Helper
Database connections are managed via `get_db()`:
```python
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE, timeout=5.0)
        g.db.execute("PRAGMA foreign_keys = ON;")
        g.db.execute("PRAGMA journal_mode = WAL;")
        g.db.execute("PRAGMA busy_timeout = 5000;")
        g.db.row_factory = sqlite3.Row
    return g.db
```
- Atomic transaction decorators (`@app.teardown_appcontext`) automatically commit successful transactions and rollback on unhandled exceptions.

---

## 9. Frontend Architecture & Design System

### 9.1 Master Design Tokens (`app.css`)
```css
:root {
  --bg-primary: #0b0f0d;       /* Pitch black background */
  --bg-secondary: #121815;     /* Dark charcoal card surface */
  --bg-surface: #18221d;       /* Elevated dialog surface */
  --accent-lime: #b7ff2a;      /* Electric neon lime accent */
  --accent-lime-dim: rgba(183, 255, 42, 0.15);
  --text-main: #f0fdf4;        /* Off-white primary typography */
  --text-muted: #8ca396;       /* Soft mint-slate muted text */
  --border-subtle: rgba(255, 255, 255, 0.08);
  --border-glow: rgba(183, 255, 42, 0.35);
  --radius-card: 16px;
  --radius-btn: 9999px;        /* Pill geometry */
}
```

### 9.2 Standardized Positional Role Colors
All player roles across the application adhere to uniform visual identifiers:
- **Batsman:** Neon Lime (`#b7ff2a`, RGB `183, 255, 42`)
- **Bowler:** Sky Cyan (`#38bdf8`, RGB `56, 189, 248`)
- **All-Rounder:** Golden Amber (`#fbbf24`, RGB `251, 191, 36`)
- **Wicketkeeper:** Coral Rose (`#fb7185`, RGB `251, 113, 133`)

---

## 10. Viewport Zoom Optimization & Zero-Scroll Compliance

To guarantee that complex dialogs render without layout degradation or unexpected vertical scrollbars on laptop displays (specifically tested at 100% and 90% browser zoom):
- Modal dialogs utilize `max-height: 90vh` with flexbox layout.
- Dialog headers and footers are non-shrinkable (`flex-shrink: 0`), while player roster containers scroll internally (`overflow-y: auto`).
- The Squad Mix visualizer uses compact padding (`12px`) and controlled margins (`14px`), guaranteeing that `#squadViewModal` maintains `diff: 0` (zero vertical scrollbar) at both 100% and 90% zoom.
- Automated Playwright verification (`check_india_scroll.js`) confirms `hasScroll: false` across all teams.

---

# PART III: COMPLETE RELATIONAL DATABASE SPECIFICATION

## 11. SQLite 3 Configuration & Entity-Relationship (ER) Diagram

- **PRAGMAs:**
  - `PRAGMA foreign_keys = ON;`
  - `PRAGMA journal_mode = WAL;`
  - `PRAGMA busy_timeout = 5000;`
- **Connection Factory:** `conn.row_factory = sqlite3.Row` for dict-like column access.

```mermaid
erDiagram
    users ||--o{ sessions : "authenticates via"
    users ||--o{ invitations : "creates / uses"
    users ||--o{ SquadSubmission : "submits"
    Team ||--o{ users : "managed by"
    Team ||--o{ Players : "employs"
    Team ||--o{ Squad : "owns"
    Team ||--o{ SeriesTeams : "participates in"
    Series ||--o{ SeriesTeams : "hosts"
    Series ||--o{ SeriesSquadPlayers : "includes"
    Team ||--o{ SeriesSquadPlayers : "fields"
    Players ||--o{ SeriesSquadPlayers : "selected as"
    Series ||--o{ SquadSubmission : "monitors"
    Team ||--o{ SquadSubmission : "submits for"
```

---

## 12. Complete DDL for All 13 Relational Tables & Entities

```sql
-- 1. Master Team Registry
CREATE TABLE Team (
    teamName     TEXT PRIMARY KEY,
    country      TEXT NOT NULL,
    headCoach    TEXT,
    managerName  TEXT,
    teamType     TEXT DEFAULT 'National',
    teamLogo     TEXT,
    countryLogo  TEXT,
    flagPath     TEXT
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

-- 3. High Performance Squad Container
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


-- 12. Real-Time Change Sequence Log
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
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    userID    INTEGER,
    action    TEXT NOT NULL,
    target    TEXT,
    detail    TEXT,
    ip        TEXT,
    created   TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS ix_audit_log_created ON audit_log(created DESC);

-- Supporting Entities:
CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT,
    updatedBy INTEGER REFERENCES users(id),
    updated TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TEXT DEFAULT (datetime('now'))
);
```

---

## 13. Database Triggers & Referential Guards

```sql
-- Team Ownership Guard
CREATE TRIGGER IF NOT EXISTS trg_squad_player_in_team
BEFORE INSERT ON SeriesSquadPlayers
WHEN NOT EXISTS (
    SELECT 1 FROM Players
    WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE
)
BEGIN
    SELECT RAISE(ABORT, 'player does not belong to this team');
END;

-- Squad Lockout Guard
CREATE TRIGGER IF NOT EXISTS trg_squad_not_locked
BEFORE INSERT ON SeriesSquadPlayers
WHEN EXISTS (
    SELECT 1 FROM SquadSubmission
    WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE AND status = 'final'
)
BEGIN
    SELECT RAISE(ABORT, 'squad is final and locked');
END;
```

---

## 14. Schema Migrations Engine History (Versions 1 to 13)

- **v1 (RBAC Users Schema):** Rebuilt `users` with 3-role CHECK constraint (`fan`, `manager`, `admin`) and manager team binding rule.
- **v2 (Sessions Architecture):** Created `sessions` table with SHA-256 token hashing and auto-expiration.
- **v3 (Manager Invitations):** Created `invitations` table with single-use cryptographic token hashes.
- **v4 (App Settings):** Established `app_settings` for dynamic site metadata and branding.
- **v5 (Media File Paths):** Added `portraitPath` to `Players` and `flagPath` to `Team`.
- **v6 (SquadSubmission Engine):** Implemented `SquadSubmission` workflow state machine (`pending` / `draft` / `final`).
- **v7 (Notifications System):** Created `notifications` table with read-receipt tracking.
- **v8 (Change Log Outbox):** Implemented `change_log` sequence table for real-time polling.
- **v9 (Security Audit Log):** Created `audit_log` for tracking administrative mutations.
- **v10 (Series Vocabulary Normalization):** Standardized legacy status values to canonical lowercase.
- **v11 (Database Security Triggers):** Applied `trg_squad_player_in_team` and `trg_squad_not_locked` triggers.
- **v12 (Player Column Cleanup):** Dropped redundant match/run counters from `Players`.
- **v13 (Series Status & Format Removal):** Permanently dropped `status`, `format`, and `season` columns from `Series` to match streamlined tournament architecture.
- **v14 (Notifications System Retirement):** Permanently dropped `notifications` table and cleaned notification change_log records, replacing offline notifications with live dynamic queries (`/api/manager/squad-requests`).

---

## 15. Master Seed Data & Initial System Accounts

### Default Administrative & Demo Accounts
- **System Administrator:** `admin@cricket.org` / `AdminPass123!` (Role: `admin`)
- **Pakistan Team Manager:** `manager.pak@cricket.org` / `ManagerPass123!` (Role: `manager`, Team: `Pakistan`)
- **India Team Manager:** `manager.ind@cricket.org` / `ManagerPass123!` (Role: `manager`, Team: `India`)
- **Registered Fan:** `fan@cricket.org` / `FanPass123!` (Role: `fan`)

### Registered National Teams
1. **Pakistan:** Asian Cricket Council, Head Coach: Gary Kirsten, Green Crest.
2. **India:** BCCI, Head Coach: Gautam Gambhir, Sky Blue Crest.
3. **Australia:** Cricket Australia, Head Coach: Andrew McDonald, Gold/Green Crest.
4. **England:** ECB, Head Coach: Brendon McCullum, Navy/Red Crest.
5. **South Africa:** CSA, Head Coach: Rob Walter, Protea Crest.

---

# PART IV: EXHAUSTIVE REST API ENDPOINT DIRECTORY (50+ ROUTES)

## 16. Authentication & User Lifecycle Endpoints
- `POST /api/login`: Validates credentials, creates a record in `sessions`, returns `{token, user}`.
- `POST /api/logout`: Deletes the active session from `sessions`.
- `POST /api/register`: Fan registration; creates a `users` record with `role='fan'`.
- `POST /api/register/manager`: Validates invitation token, registers user, binds `teamName`, marks token as used.
- `GET /api/me` / `GET /api/auth/me`: Retrieves current authenticated user profile.
- `PUT /api/me`: Updates profile details (display name, email).
- `PUT /api/me/password`: Secure password update with current password verification.
- `POST /api/me/avatar`: Uploads and stores custom profile picture.
- `DELETE /api/me/avatar`: Removes custom avatar.
- `GET /api/invitations/<token>`: Public validation of an invitation token string.

## 17. Administrative Governance & Invitation Endpoints
- `GET /api/admin/managers`: Returns list of all team managers with team assignments.
- `POST /api/admin/managers/invite`: Generates cryptographic invite token.
- `DELETE /api/admin/invitations/<id>`: Revokes a pending invitation token.
- `POST /api/admin/managers/<id>/revoke`: Suspends manager access.
- `POST /api/admin/managers/<id>/reinstate`: Reinstates suspended manager.
- `DELETE /api/admin/managers/<id>`: Deletes manager account.
- `GET /api/admin/invitations`: Lists all pending, used, and revoked invitations.
- `PUT /api/admin/settings`: Updates global application settings (`siteName`).
- `POST /api/admin/settings/logo`: Uploads master platform branding logo.

## 18. Teams Management Endpoints
- `GET /api/teams`: Returns list of all cricket teams with coaching staff, flags, and logos.
- `POST /api/teams`: Admin endpoint to register a new national team.
- `GET /api/teams/<name>`: Retrieves detailed single-team profile and players.
- `PUT /api/teams/<name>`: Admin endpoint to update team metadata.
- `DELETE /api/teams/<name>`: Admin endpoint to delete team.
- `POST /api/teams/<name>/flag`: Uploads and sets team flag/emblem.

## 19. Players Registry Endpoints
- `GET /api/players`: Retrieves player catalog with query params (`q`, `role`, `team`).
- `POST /api/players`: Admin endpoint to create a new player record.
- `GET /api/players/<pid>`: Returns comprehensive player profile and metrics.
- `PUT /api/players/<pid>`: Admin/Manager endpoint to update player stats and details.
- `DELETE /api/players/<pid>`: Admin endpoint to delete player record.
- `PUT /api/players/<pid>/assignment`: Reassigns a player to another national team.
- `POST /api/players/<pid>/portrait`: Uploads official player portrait image.

## 20. Tournaments, Series & Squad Endpoints
- `GET /api/series`: Returns list of tournaments/series, participating teams, and submission states.
- `POST /api/series`: Admin endpoint to create new tournament and assign participating teams.
- `GET /api/series/<id>`: Retrieves single tournament details and competing nations.
- `PUT /api/series/<id>`: Admin endpoint to update series details.
- `DELETE /api/series/<id>`: Admin endpoint to delete series and associated drafts.
- `GET /api/series/<id>/squad/own`: Manager endpoint to fetch active squad draft for assigned team.
- `PUT /api/series/<id>/squad/own`: Manager endpoint to save squad draft (`SquadSubmission.status = 'draft'`).
- `POST /api/series/<id>/squad/own/submit`: Formally locks squad (`status = 'final'`). Validates 11–25 count and minimum 1 wicketkeeper.
- `GET /api/series/<id>/teams/<name>/squad`: Public endpoint to view finalized or draft squad roster, role breakdown counts, and Squad Strength score.

## 21. Real-Time Polling & Server-Sent Events
- `GET /api/changes`: Polling fallback for real-time change events from `change_log`.
- `GET /api/events`: Server-Sent Events stream for instantaneous client-side UI sync.
- `POST /api/events/ticket`: Issues single-use scoped ticket for SSE connection auth.
- Note: The legacy `/api/notifications` inbox system was decommissioned in Migration 14 in favor of dynamic squad request polling via `/api/manager/squad-requests`.
- `GET /api/changes`: Real-time long-poll endpoint tracking sequence entries in `change_log`.
- `GET /api/events`: Server-Sent Events (SSE) event stream for live client updates.
- `POST /api/events/ticket`: Issues single-use ticket for SSE authorization.

## 22. System Diagnostics & Overview Endpoints
- `GET /api/stats/overview`: Returns platform aggregates (total teams, players, series, managers).
- `GET /api/settings`: Returns public application settings.
- `POST /api/contact`: Captures feedback from public landing page contact modal.
- `POST /api/seed`: Admin endpoint to trigger database re-seeding.

---

# PART V: SERIES SQUAD DRAFTING & VIEWING ENGINE DEEP DIVE

## 23. Manager Squad Selection Engine (`#squadSelectModal`)
- Accessible strictly to the authenticated manager representing that nation.
- **Real-Time Validation:** Enforces 11 minimum / 25 maximum player limits and requires at least 1 designated Wicketkeeper (`playerRole = 'Wicket-Keeper'`).
- **Draft Saving:** Clicking "Save Draft" commits selections to `SeriesSquadPlayers` with status `draft`.
- **Lockout Submission:** Clicking "Submit & Lock Squad" verifies constraints, prompts confirmation, sets status to `final`, and engages database triggers to prevent modifications.

## 24. Public View Squad Engine (`#squadViewModal`) & Upgraded Squad Mix
Available to all visitors to inspect official team squads:
1. **Header & Status:** National crest, series title, and submission status badge (`sv-badge-ready`, `sv-badge-partial`, `sv-badge-empty`).
2. **Squad Strength Indicator:** Calculates composite rating score based on player rankings and statistical averages.
3. **Segmented Distribution Meter Bar:** Proportional 4-color meter showing balance across Batsmen (`#b7ff2a`), Bowlers (`#38bdf8`), All-Rounders (`#fbbf24`), and Wicketkeepers (`#fb7185`).
4. **Four Detailed Role Cards:** Displays role title, colored indicator dot, player count, squad percentage, and mini progress bar.
5. **Scrollable Player Grid:** Two-column card grid listing selected athletes with avatars and playing styles.
6. **Zero-Scroll Standard:** Strict flexbox and padding bounds guarantee `diff: 0` (zero vertical window scrollbar) at both 100% and 90% zoom.

---

# PART VI: SECURITY, RBAC & SESSION PIPELINE

## 25. Multi-Tenant RBAC Permissions Matrix

| Capability / Action | Guest (Public) | Fan (Registered) | Team Manager | Administrator |
|---|:---:|:---:|:---:|:---:|
| Browse Landing, Teams & Players | ✅ | ✅ | ✅ | ✅ |
| View Player Profile & Detailed Stats | ✅ | ✅ | ✅ | ✅ |
| View Series & Public Squad Mix | ✅ | ✅ | ✅ | ✅ |
| Submit Contact Messages | ✅ | ✅ | ✅ | ✅ |
| Manage User Profile & Password | ❌ | ✅ | ✅ | ✅ |
| Receive Targeted Notifications | ❌ | ❌ | ✅ | ❌ |
| Draft Squad for Assigned Team | ❌ | ❌ | ✅ (Own Team Only) | ❌ |
| Submit & Lock Squad Roster | ❌ | ❌ | ✅ (Own Team Only) | ❌ |
| Issue Manager Invitation Tokens | ❌ | ❌ | ❌ | ✅ |
| Manage System Users (Revoke/Reinstate)| ❌ | ❌ | ❌ | ✅ |
| Create / Edit / Delete Teams | ❌ | ❌ | ❌ | ✅ |
| Create / Edit / Delete Players | ❌ | ❌ | ❌ | ✅ |
| Create / Manage Tournaments & Series | ❌ | ❌ | ❌ | ✅ |
| View System Audit & Event Logs | ❌ | ❌ | ❌ | ✅ |

---

## 26. Cryptographic Token & Session Pipeline

- **Password Hashing:** Stored as `pbkdf2:sha256` Werkzeug cryptographic hashes.
- **Bearer Tokens:** 64-character unguessable hex strings generated via `secrets.token_hex(32)`.
- **Session Lifespan:** Validated against `sessions.expiresAt` with sliding `lastSeen` timestamps.
- **Invitation Tokens:** 32-byte tokens hashed into `invitations.tokenHash`, expiring in 7 days or upon single use.

---

# PART VII: AUTOMATED TESTING & QUALITY ASSURANCE

## 27. Pytest Automated RBAC Suite (17 Integration Tests)

Located in [`tests/test_rbac_constraints.py`](file:///c:/Users/E-TIME/Cricket%20Team%20%26%20Player%20Registry/tests/test_rbac_constraints.py):
- **Authorization Boundaries:** Validates rejection of unauthenticated writes across protected routes.
- **Cross-Team Manager Isolation:** Confirms that Manager A cannot view draft squads or modify submissions belonging to Manager B.
- **Squad Size Boundary Enforcement:** Asserts HTTP 400 rejection for squad submissions with < 11 players or > 25 players.
- **Mandatory Keeper Rule:** Asserts HTTP 400 rejection if no designated wicketkeeper is present.
- **Database Trigger Abortion:** Confirms SQLite `RAISE(ABORT)` triggers halt illegal insertions directly at SQL engine level.
- **Session Expiration:** Confirms expired bearer tokens are invalidated immediately.
- **Execution Summary:** 17 collected items, 16 passed, 1 skipped in 24.11s.

---

## 28. Playwright Headless Browser Verification Suite

Automated headless Chromium scripts located in `scratch/`:
- `verify_all_modals.js`: Traverses all national squads, measures DOM bounding client rects, and verifies modal dialog dimensions.
- `check_india_scroll.js`: Measures `document.documentElement.scrollHeight` vs. `clientHeight` across viewports.
- **Verification Result:** Confirmed `hasScroll: false` and `diff: 0` (zero window scrollbar) at both 100% and 90% browser zoom levels.

---

# PART VIII: OPERATIONS, MAINTENANCE & EVOLUTION LOG

## 29. Operations, Execution & Maintenance Quick Reference

### Launching the Application Server
```bash
# Windows Quick Launcher:
Start_App.bat

# Manual Python WSGI invocation:
python app.py --port 5001
```
Open web browser at: `http://localhost:5001/`

### Database Maintenance Commands
```bash
# Apply pending progressive migrations:
python migrations.py

# Inspect active database schema:
python print_schema.py

# Reset database to initial clean seed state:
python reset_db.py
```

### Troubleshooting
- **Port 5001 Conflict:** Terminate existing Python instances via PowerShell: `Get-Process python | Stop-Process -Force`.
- **Database Concurrency in WAL Mode:** Ensure SQLite temporary files (`cricket_stats.db-wal` and `cricket_stats.db-shm`) have write permissions.

---

## 30. Architectural Evolution & Decommissioning Log

1. **Tournament Status Removal:** Permanently dropped `running`, `upcoming`, and `finished` tournament status tags from frontend views and database schema (`Series` table).
2. **Calendar & Format Cleanup:** Removed calendar date pickers and format selectors from the Series page and Admin Console.
3. **Sorting Filters Removed:** Eliminated redundant client-side sorting dropdowns from Teams and Series pages.
4. **Inbox Page Decommissioned:** Removed standalone inbox view (`inbox.html`) in favor of direct notification APIs.
5. **Upgraded Squad Mix Implemented:** Added Squad Strength rating, 4-color segmented balance meter bar, and 4 detailed role cards inside `#squadViewModal`.
6. **Zero-Scroll Modal Compliance:** Adjusted dialog flexbox constraints and CSS class naming (`.sv-badge-empty`, `.sv-badge-ready`, `.sv-badge-partial`), eliminating vertical scrollbars at both 100% and 90% zoom levels.
