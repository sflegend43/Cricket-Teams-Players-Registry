# scratch/build_master_implementation_plan.py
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

with open(os.path.join(BASE_DIR, 'implementation_plan.md'), 'r', encoding='utf-8') as f:
    plan = f.read()

# 1. Update Database design section on Page 8
old_db_design = """##### II. Database Design
The relational database (`cricket_stats.db`) comprises 12 primary entities:
1. `users`: Stores user identity, hashed credentials, assigned role (`admin`, `manager`, `fan`), bound `teamName`, status (`active`, `revoked`), and timestamps.
2. `Team`: Stores national team metadata (`teamName` PK, `country`, `headCoach`, `managerName`, `teamLogo`, `flagPath`).
3. `Players`: Stores comprehensive player data (`playerID` PK, `playerName`, `playerDOB`, `playerRole`, `teamName` FK, `battingStyle`, `bowlingStyle`, `portraitPath`).
4. `Squad`: Stores national training squad configurations.
5. `Series`: Stores international tournaments and series records (`seriesID` PK, `seriesName`, `seriesType`, `teamsCount`).
6. `SeriesTeams`: Junction entity linking participating teams to specific series.
7. `SeriesSquadPlayers`: Detailed roster table recording which players are selected for a specific team in a given series, including captaincy flags.
8. `SquadSubmission`: State-tracking entity managing squad progress (`pending`, `draft`, `final`) and submission timestamps.
9. `invitations`: Cryptographically secure invitation tokens for team manager registration.
10. `sessions`: Secure user session tokens with automatic TTL expiration.
11. `change_log` & `audit_log`: Enterprise auditing tracking administrative actions, user logins, and record mutations.
12. `schema_version`: Tracks applied migration levels."""

new_db_design = """##### II. Database Design
The relational database (`cricket_stats.db`) operates at Schema Version 14 with Write-Ahead Logging (`WAL`) enabled, foreign key constraints active (`PRAGMA foreign_keys = ON`), and comprises exactly 15 application tables plus SQLite's internal `sqlite_sequence` table:
1. `Team`: Master team registry (`teamName` PK, `country`, `headCoach`, `managerName`, `teamType`, `teamLogo`, `countryLogo`, `flagPath`). No captain column and no win/loss records.
2. `Players`: Master player registry (`playerID` PK, `playerName`, `playerDOB`, `playerNationality`, `playerRole`, `teamName` FK ON DELETE SET NULL, `playerPic`, `battingStyle`, `bowlingStyle`, `battingOrder`, `battingPosition`, `portraitPath`). Career aggregate runs, wickets, averages, and ICC rankings are not stored.
3. `Squad`: Dormant legacy Phase 1 squad container (10 national squads, format 'All-Format', playerCount 25).
4. `Series`: Master tournament records (`seriesID` PK, `seriesName`, `seriesType`, `teamsCount`). No dates, seasons, or status columns.
5. `SeriesTeams`: Junction entity linking enrolled teams to tournaments (`seriesID`, `teamName`, ON DELETE CASCADE).
6. `SeriesSquadPlayers`: Tournament squad rosters (`seriesID`, `teamName`, `playerID`, `isCaptain`, `isViceCaptain`, ON DELETE CASCADE).
7. `users`: Multi-tenant user accounts (`id` PK, `fullname`, `email` UNIQUE NOCASE, `password`, `role` CHECK fan/manager/admin, `teamName` FK, `status` CHECK active/revoked, `avatarPath`, `created`, `lastLogin`, `createdBy`). Partial unique index `uq_one_active_manager_per_team` enforces one active manager per team.
8. `sessions`: Bearer session tokens (`tokenHash` PK, `userID` ON DELETE CASCADE, `created`, `lastSeen`, `expiresAt`, `userAgent`). Stores SHA-256 hashes of 43-character URL-safe tokens with a 7-day sliding expiry.
9. `invitations`: Single-use manager invitation tokens (`id` PK, `tokenHash` UNIQUE, `teamName` ON DELETE CASCADE, `email`, `createdBy`, `createdAt`, `expiresAt`, `usedAt`, `usedBy`, `revokedAt`). Token expires in 3 days; index `uq_one_open_invite_per_team` enforces one open invitation per team.
10. `SquadSubmission`: Tournament squad state machine ((`seriesID`, `teamName`) PK, `status` CHECK pending/draft/final, `submittedBy`, `updated`, `finalizedAt`, ON DELETE CASCADE).
11. `app_settings`: Global branding configuration (`key` PK, `value`, `updatedBy`, `updated`). Stores `siteName` (default 'CricketStats Pro') and `logoPath`.
12. `change_log`: Real-time sequence log (`seq` PK, `entity`, `entityKey`, `action`, `scopeTeam`, `scopeUserID`, `created`) powering delta polling and SSE.
13. `audit_log`: Immutable security audit trail (`id` PK, `userID`, `action`, `target`, `detail`, `ip`, `created`). No foreign key on `userID`, preserving logs when accounts are removed.
14. `contact_messages`: Public feedback submissions (`id` PK, `name`, `email`, `message`, `created`).
15. `schema_version`: Migration tracking ledger (`version` PK, `applied_at`). Tracks migrations v1 through v14."""

plan = plan.replace(old_db_design, new_db_design)

# 2. Update System Flowchart on Page 8
old_plan_flow = """```mermaid
flowchart TD
    PublicUser([Visitor / Fan]) --> Landing[Landing Page]
    Landing --> TeamsView[Teams Directory]
    Landing --> PlayersView[Player Registry]
    Landing --> SeriesView[Tournaments & Series]
    TeamsView --> RosterView[Team Roster Page]
    PlayersView --> PlayerModal[Player Profile Modal]
    SeriesView --> ViewSquadModal[View Squad Modal with Squad Mix]

    TeamManager([Team Manager]) --> LoginAuth[Login / Token Register]
    LoginAuth --> ManagerSeries[Series Page with Manager Controls]
    ManagerSeries --> SelectSquadModal[Select Squad Modal]
    SelectSquadModal -- "Select 11-25 Players + Keeper" --> ValidateRules{Valid Squad?}
    ValidateRules -- "Pass" --> SubmitSquad[Submit & Lock Squad]
    ValidateRules -- "Fail" --> RealtimeError[Display Warning / Block Submit]

    SysAdmin([System Administrator]) --> AdminAuth[Admin Login]
    AdminAuth --> AdminConsole[Admin Console Dashboard]
    AdminConsole --> ManageUsers[Invite / Manage Managers]
    AdminConsole --> ManageSeries[Create Series & Assign Teams]
    AdminConsole --> ManageTeamsPlayers[CRUD Teams & Players]
```"""

new_plan_flow = """```mermaid
flowchart TD
    PublicUser([Public Visitor / Guest]) --> Landing[Landing Page / Contact Modal]
    Landing --> AuthGateway{Authenticate}
    AuthGateway -- "Fan Signup" --> SignupPage[signup.html -> Redirects to login.html]
    AuthGateway -- "Token Invite" --> MgrReg[register-manager.html]
    AuthGateway -- "Login" --> LoginPage[login.html]
    LoginPage --> Dashboard[index.html Authenticated Dashboard]

    Dashboard --> TeamsView[Teams Directory teams.html]
    Dashboard --> PlayersView[Player Registry players.html]
    Dashboard --> SeriesView[Tournaments & Series series.html]
    TeamsView --> RosterView[Team Roster Page roster.html]
    PlayersView --> PlayerModal[Player Detail Modal #playerCardModal]
    SeriesView --> ViewSquadModal[View Squad Modal #squadViewModal]

    TeamManager([Team Manager]) --> Dashboard
    SeriesView -- "Own Enrolled Team" --> SelectSquadModal[Select Squad Modal #squadSelectModal]
    SelectSquadModal -- "Pick 11-25 Players + Keeper" --> ValidateRules{Browser & DB Rules}
    ValidateRules -- "Valid" --> SubmitSquad[Submit & Lock Squad - Permanent]
    ValidateRules -- "Invalid" --> RealtimeError[Display Warning / Block Submit]

    SysAdmin([System Administrator]) --> Dashboard
    Dashboard --> AdminConsole[Admin Console admin.html]
    AdminConsole --> ManageUsers[Manager Accounts & Invitations Tab]
    AdminConsole --> ManageBranding[Platform Branding Tab]
    TeamsView -- "Admin Role" --> TeamCRUD[Add/Edit/Delete Team Modals]
    PlayersView -- "Admin Role" --> PlayerCRUD[Add/Edit/Delete Player Modals]
    SeriesView -- "Admin Role" --> SeriesCRUD[Create/Edit/Delete Series Modals]
```"""

plan = plan.replace(old_plan_flow, new_plan_flow)

# 3. Append PART A, PART B, and PART C to implementation_plan.md
parts_abc = f"""

---

# PART A: VERIFIED FACT SHEET & ARCHITECTURAL BASELINE REFERENCE

*(Source: `verification/2/verified_fact_sheet.md`, verified against `cricket_stats.db`, `app.py`, `rbac.py`, `migrations.py`, and test executions).*

{fact_sheet}

---

# PART B: COMPREHENSIVE VERIFICATION QUESTIONNAIRE & EVIDENCE-BACKED ANSWERS (ROUND 1: Q1 TO Q94)

*(Source: `verification/1/ANSWERS.md` - Evidence-backed empirical answers covering the complete system architecture, database queries, security mechanisms, API routes, and test suite).*

{answers_r1}

---

# PART C: FOLLOW-UP VERIFICATION & INCONSISTENCY RESOLUTIONS (ROUND 2: C1 TO C18)

*(Source: `verification/2/ANSWERS_ROUND2.md` - Conclusive resolutions to contradictions C1 through C18, settling guest access boundaries, table naming, exact role values, and complete screenshot evidence).*

{answers_r2}
"""

plan = plan + parts_abc

# Apply rule R-02: Zero em dashes in final output
plan = strip_em_dashes(plan)

with open(os.path.join(BASE_DIR, 'implementation_plan.md'), 'w', encoding='utf-8') as f:
    f.write(plan)

print(f"implementation_plan.md updated successfully! Total length: {len(plan)} characters.")
