# PART 1: Project Identity, Purpose and Stakeholders

## 1.1 Project Identity & System Designation

- **Formal Academic Title:** Cricket Team & Player Registry System [VERIFIED: SRS Report Prototype title, `AGENTS.md`]
- **Public Brand Name / Application Header:** CricketStats Pro [VERIFIED: `app_settings` table, `navbar.js:58`]
- **System Classification:** Centralized Administrative Sports Registry, Roster Information System, and Tournament Squad Eligibility Governance Platform.
- **Repository Root:** `c:\Users\E-TIME\Cricket Team & Player Registry`
- **Application Entry Point:** `Start_App.bat` (launches browser at `http://127.0.0.1:5001/` and runs `python app.py`) [VERIFIED: `Start_App.bat`]

---

## 1.2 Problem Statement & Core Value Proposition

Modern multi-team cricket tournaments require strict administrative governance over which players are officially contracted to which national teams, and which subsets of registered players are legally enrolled into tournament squads.

Before this system:
1. **Roster Tampering:** Team managers could unilaterally enroll ringers, unregistered athletes, or players legally contracted to rival teams into tournament squads.
2. **Post-Deadline Alterations:** Squads were subject to post-announcement edits and disputes, lacking immutable submission locks.
3. **Fragmented Information:** Fans and tournament officials had no single, authenticated digital ledger to inspect authorized rosters, manager credentials, and team metadata.
4. **Data Overload:** Bloated scoring engines and real-time live match trackers frequently eclipsed core compliance records.

The **Cricket Team & Player Registry System** solves these operational problems by providing an audited, role-gated digital clearinghouse that governs:
- Official national team profiles, crests, flags, and coaching staff.
- Centralized player registration with synchronized batting/bowling specialties and batting order assignments.
- Cryptographically verified, one-manager-per-team delegation via single-use invitation tokens.
- Strict two-stage tournament squad workflows (`draft` -> `final`) backed by database-level triggers that make finalized squads permanently immutable.

---

## 1.3 Intended Users & Stakeholder Ecosystem

| Stakeholder Group | Role Identifier | Primary Motivation & Objectives | System Interaction Mode |
|---|---|---|---|
| **System Administrator** | `admin` | Overall platform governance, national team registration, tournament/series creation, manager delegation via cryptographic email invitations, global branding. | Full administrative privileges across all domains. Excluded from drafting squads (cannot pick squads for teams). |
| **Team Manager** | `manager` | Official representative of a specific national team (e.g., Pakistan Cricket Team). Responsible for maintaining own team player portraits, editing player profiles, drafting tournament squads, and formally submitting finalized squads. | Strictly scoped to own team. Isolated by SQL scoping; cannot edit rival team players or draft rival squads. |
| **Cricket Fan / General Public** | `fan` | Enthusiast wanting an authentic, ad-free registry to explore national teams, rosters, player profiles, and tournament squad rosters. | Authenticated read-only access. Cannot modify rosters, teams, or squads. |
| **Anonymous Visitor** | `Guest` | Unauthenticated public visitor arriving at the domain root. | Restricted to `landing.html`, `login.html`, `signup.html`, and `register-manager.html`. Completely blocked from viewing registry data. |
| **Academic Evaluators** | Examiners | Assessing architectural soundness, database normalization, RBAC security, and requirement traceability. | Audit compliance, test verification, and documentation consistency. |

---

## 1.4 Business Objectives

- **OBJ-01: Absolute Team-Player Integrity:** Ensure zero player poaching or cross-assignment by cryptographically binding managers to exactly one team, and enforcing database foreign keys and triggers on squad selections.
- **OBJ-02: Cryptographic Delegation:** Eliminate unauthorized manager accounts by enforcing that managers can only be created through single-use, admin-issued invitation tokens expiring in 72 hours.
- **OBJ-03: Permanent Squad Immutability:** Guarantee that once a manager formally finalizes a tournament squad (minimum 11 players), the database trigger permanently prevents any insertion, deletion, or modification of that squad.
- **OBJ-04: Multi-Tiered Authorization:** Ensure unauthenticated guests cannot scrape or access proprietary team data, while strictly separating administrative oversight from manager operational duties.
- **OBJ-05: Zero External Database Bloat:** Run an entirely self-contained, lightweight Python/SQLite architecture capable of operating in local institutional networks without complex database server setups.

---

## 1.5 System Scope Boundaries

### In-Scope Capabilities (Implemented and Verified)
- [x] **Authentication & Session Security:** Token-based authentication using SHA-256 hashed session tokens, sliding 7-day expiration, and PBKDF2:SHA256 password hashing. [VERIFIED: `rbac.py:41`, `rbac.py:120`]
- [x] **Role-Based Access Control (RBAC):** Gated decorator `@access('admin', 'manager', 'fan')` covering all 52 API endpoints. [VERIFIED: `tests/test_rbac_constraints.py::test_policy_coverage`]
- [x] **Manager Invitation Lifecycle:** Cryptographic invitation generation, expiry enforcement (3 days), single-use redemption, revocation, and reinstatement. [VERIFIED: `app.py:340`, `app.py:480`]
- [x] **National Team Governance:** Team directory with coach, manager, country, custom flag, and logo uploads. [VERIFIED: `app.py:530`]
- [x] **Player Profile Management:** Centralized player directory with player ID, date of birth, nationality, role, batting style, bowling style, and batting position code/label synchronization. [VERIFIED: `app.py:770`]
- [x] **Tournament & Bilateral Series Management:** Multi-team tournament creation (minimum 2 teams), team enrollment, and series catalogue. [VERIFIED: `app.py:990`]
- [x] **Two-Stage Squad Workflow:** Manager-only squad selection (`draft` saving without minimum constraint, `final` submission requiring minimum 11 players). [VERIFIED: `app.py:1090-1160`]
- [x] **Squad Composition Analytics ("Squad Mix"):** Real-time breakdown of specialist keepers, batters, all-rounders, and bowlers with segmented visual distribution meter. [VERIFIED: `series.js:6140`]
- [x] **Audit & Change Logging:** Transactional audit log recording user actions and transactional change log tracking entity mutations. [VERIFIED: `app.py:140`, `app.py:1060`]
- [x] **Image Processing Pipeline:** Automated sanitization, resizing, EXIF stripping, and UUID storage for portraits, flags, crests, and branding logos. [VERIFIED: `media.py:40`]

### Explicitly Out-of-Scope (What this System is NOT)
To avoid false expectations in academic reports, the system is explicitly defined as **NOT** including the following:
1. **NOT a Live Match Scoring Engine:** Does not record balls, runs, overs, extras, wickets, or pitch events. (Dead scoring stubs in `transitions.js` were abandoned). [VERIFIED: Part 0 Conflict 18]
2. **NOT a Career Statistics Tracker:** Does not track historical runs, career wickets, batting averages, or strike rates. Columns `matchesPlayed`, `runsScored`, `wicketsTaken` were deliberately purged in Migration 12. [VERIFIED: `migrations.py:346`]
3. **NOT an ICC Rankings Engine:** Does not calculate team or player world rankings. The UI element "Squad Strength" is literally a display of the team's total player count (`squad.length`). [VERIFIED: `series.js:6112`]
4. **NOT an E-Commerce or Ticketing Portal:** Does not process ticket sales, gate passes, or seat reservations. The route `/api/events/ticket` is a dead stub returning dummy JSON. [VERIFIED: `app.py:1455`]
5. **NOT an Email Service / SMTP Gateway:** Does not transmit real emails. Invitation links and tokens are displayed directly in the admin UI for manual dispatch. Password reset via email is non-existent. [VERIFIED: `admin.html:380`]
6. **NOT an Automated Match Scheduler:** Does not generate round-robin fixtures, brackets, match times, or venues. Series only track enrolled participating teams. [VERIFIED: `app.py:1020`]
7. **NOT a Fantasy Cricket League:** Does not support user fantasy teams, credits, transfers, or point computations.

---

## 1.6 Architectural Scope Rationale ("Why")

- **Why a Registry Rather than a Full Scoring Engine?**
  - `Why (evidence)`: The project requirements focus on identity, authorization, eligibility validation, and data governance. Building a live ball-by-ball scoring engine requires massive state machines and WebSockets that dilute the core evaluation criteria of relational database integrity, foreign keys, triggers, and RBAC.
  - `Why (inferred)`: High-fidelity scoring engines are commercially solved (e.g. Cricinfo, Cricbuzz), whereas bespoke tournament organizers specifically struggle with legal eligibility, proof of contracting, and squad lockout disputes.
- **Why Drop Career Statistics in Migration 12?**
  - `Why (evidence)`: Migration 12 explicitly dropped `matchesPlayed`, `runsScored`, `wicketsTaken` from the `Players` table (`migrations.py:346`).
  - `Why (inferred)`: Storing static career runs in a registry table without a underlying transactional match engine inevitably causes stale data. Without recording every match played, static run totals become unverified numbers that violate data integrity principles.
- **Why Drop Series Status Lifecycle in Migration 13?**
  - `Why (evidence)`: Migration 13 dropped `status`, `format`, `season` from `Series` table and deleted triggers `trg_series_status_ins`, `trg_series_status_upd`, `trg_series_terminal` (`migrations.py:360`).
  - `Why (inferred)`: Series status transitions (`upcoming` -> `running` -> `finished`) required complex calendar triggers and external score reporting to advance. Without live match scoring to determine when a series is "running" or "finished", manual status updating added administrative friction without operational utility.
- **Why Drop Notifications in Migration 14?**
  - `Why (evidence)`: Migration 14 dropped the `notifications` table and cleaned change log entries (`migrations.py:378`).
  - `Why (inferred)`: In-app notification bells require background polling or WebSockets. With managers and admins working in a direct workflow, banner toasts and modal alerts provided direct feedback without maintaining an inbox table.
