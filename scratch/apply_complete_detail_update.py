# scratch/apply_complete_detail_update.py
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def strip_em_dashes(text: str) -> str:
    # Rule R-02: FORBIDDEN em dash character in any text
    return text.replace('\u2014', ' - ').replace('—', ' - ')

# Read verification sources
with open(os.path.join(BASE_DIR, 'verification', '2', 'verified_fact_sheet.md'), 'r', encoding='utf-8') as f:
    fact_sheet = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'verification', '1', 'ANSWERS.md'), 'r', encoding='utf-8') as f:
    answers_r1 = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'verification', '2', 'ANSWERS_ROUND2.md'), 'r', encoding='utf-8') as f:
    answers_r2 = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'complete-detail.md'), 'r', encoding='utf-8') as f:
    cd = f.read()

# Let's perform all updates to cd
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
  - [53. Final Verification Verification Coverage & Sign-Off](#53-final-verification-coverage--sign-off)"""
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

print("Abstract, intro, objectives, tools updated.")
