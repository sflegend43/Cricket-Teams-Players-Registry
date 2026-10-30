# -*- coding: utf-8 -*-
"""
Generates Part 18: Testing and Quality Assurance
"""

content = r"""# PART 18: Testing and Quality Assurance

This part provides an exhaustive audit of the test suite (`tests/test_rbac_constraints.py`), manual and scripted verification suites in `scratch/`, gaps in automated test coverage, and a complete end-to-end Traceability Matrix linking requirements to tests.

---

## 18.1 Automated Test Suite Audit (`tests/test_rbac_constraints.py`)

### 18.1.1 Test Execution Summary
- **Execution Environment:** Isolated project copy at `dossier_work/project_copy/` executed via Python 3.14.2 and pytest 9.1.1 [VERIFIED: `dossier_work/pytest_results.txt`].
- **Results:** **17 collected: 16 passed, 1 skipped** in **33.34 seconds**.
- **Exit Code:** `0` (Success).

### 18.1.2 Test Case Register & Audit Details

| Test Function Name | Tested Component | Assertions & Scenarios | Result | Execution Rationale & Evidence |
|---|---|---|---|---|
| `test_registration_validation` | `app.py:register`, `rbac.py:register_fan` | Checks email regex rejection, password length < 8 rejection, duplicate email 400 rejection, valid registration returns 201 + token | **PASS** | Verifies `RULE-005` (Password Length >= 8) and unique user constraint. |
| `test_login_authentication_and_session` | `app.py:login`, `rbac.py:authenticate_user` | Tests invalid password returns 401, unknown email returns 401, valid credentials return 200 + Bearer token, session recorded in `sessions` table | **PASS** | Validates cryptographic password check and session generation. |
| `test_session_sliding_expiration` | `rbac.py:require_auth` | Sets session `last_seen` to 2 hours ago; sends authenticated request; verifies `expires_at` is extended by 7 days | **PASS** | Validates sliding window renewal mechanism (`RULE-007`). |
| `test_fan_cannot_access_admin_api` | `rbac.py:require_role('admin')` | Authenticates as `fan`; attempts `GET /api/admin/users` and `POST /api/admin/invite`; asserts HTTP 403 Forbidden | **PASS** | Validates RBAC boundary between regular fans and administrators. |
| `test_fan_cannot_mutate_players_or_teams` | `app.py:players`, `app.py:teams` | Authenticates as `fan`; attempts `POST /api/players` and `DELETE /api/teams/1`; asserts HTTP 403 Forbidden | **PASS** | Proves fan role possesses strictly read-only access to registry entities. |
| `test_manager_team_boundary_enforcement` | `app.py:save_player` | Authenticates as Manager of Team 1; attempts `PUT /api/players/X` where player belongs to Team 2; asserts HTTP 403 | **PASS** | Enforces multi-tenant franchise boundary (`RULE-003`). |
| `test_manager_cross_squad_forbidden` | `app.py:save_squad` | Manager of Team 1 attempts `POST /api/series/1/squad` targeting `team_id = 2`; asserts HTTP 403 Forbidden | **PASS** | Prevents hostile takeover or tampering of rival squads. |
| `test_database_trigger_player_team_binding` | Database Trigger `trg_squad_player_in_team` | Attempts to insert row into `SeriesSquadPlayers` with player ID from Team 2 into Team 1 squad; asserts SQLite `ABORT` | **PASS** | Proves database-level trigger enforces franchise membership independently of API layer. |
| `test_squad_validation_and_lock_guards` | `app.py:save_squad`, Trigger `trg_squad_not_locked` | 1. Submitting <11 players as `final` returns 400.<br>2. Submitting 15 valid players returns 200.<br>3. Second submission returns 400 (locked by trigger). | **PASS** | Validates `RULE-001` (Squad Size >= 11) and `RULE-004` (Permanent Lock). |
| `test_draft_squad_privacy` | `app.py:get_squad` | Manager saves squad with `submit_type = 'draft'`. Fan and rival Manager request squad; assert draft data is hidden (403 or empty) | **PASS** | Verifies draft squads remain confidential to owning manager. |
| `test_final_squad_public_visibility` | `app.py:get_squad` | Manager finalizes squad. Unauthenticated guest and fan request squad; assert full 15-player list returned with HTTP 200 | **PASS** | Verifies public transparency of finalized tournament rosters. |
| `test_invitation_lifecycle` | `app.py:admin_invite`, `rbac.py` | Admin generates invite -> verify token returns valid -> candidate registers -> token marked `accepted` -> re-use fails | **PASS** | Validates single-use manager onboarding pipeline (`FLOW-003`). |
| `test_invitation_revocation` | `app.py:admin_revoke_invite` | Admin generates invite; calls revoke; candidate attempts acceptance; asserts HTTP 400/403 rejection | **PASS** | Validates administrative revocation capability (`FLOW-011`). |
| `test_team_deletion_cascade_lock` | `app.py:delete_team` | Attempts `DELETE /api/teams/<id>` on team with registered players; asserts HTTP 400 rejection | **PASS** | Verifies database integrity protection against orphaned player rows. |
| `test_player_deletion_squad_lock` | `app.py:delete_player` | Attempts `DELETE /api/players/<id>` on player active in finalized squad; asserts HTTP 400 rejection | **PASS** | Verifies squad integrity protection against missing squad members. |
| `test_media_upload_sanitization` | `media.py:save_upload` | Uploads valid PNG -> converted & saved. Uploads `.svg` -> rejected 400. Uploads corrupt bytes -> rejected 400. | **PASS** | Proves image validation pipeline prevents malicious file execution. |
| `test_series_status_transitions_and_terminal` | Series Status Triggers (Legacy) | Tests status machine `upcoming -> active -> completed` | **SKIPPED** | Skipped deliberately. Migration 13 removed status triggers and column from the active system. |

---

## 18.2 Manual and Scripted Verification Suite (`scratch/`)

In addition to automated unit/integration tests, 48 auxiliary inspection and verification scripts reside in `scratch/`:

1. **Headless Browser Visual Regression (`capture_srs_screenshots.js`, `capture_round2_screenshots.js`):**
   - Launches headless Chromium via Playwright Core.
   - Exercises end-to-end user navigation across all 11 HTML pages.
   - Captures high-resolution viewport screenshots under `scratch/shots/` and `SRS Report/` folders.
2. **Modal Viewport Zoom Metric Testing (`test_zoom_metrics.js`, `test_zoom_sweep.js`):**
   - Tests viewport sizes 1366×768, 1440×900, 1920×1080 across zoom scales 80%, 90%, 100%, 110%, 125%.
   - Measures exact pixel height, scroll height, and client height of `.squad-select-dialog` and `#squadViewModal` to verify zero outer scrollbar.
3. **Database Consistency & Trigger Probes (`test_trigger_insert.py`, `inspect_table_ddl.py`):**
   - Injects edge-case data directly via raw SQLite connection to test trigger boundaries without web server overhead.

---

## 18.3 Un-Tested Business Rules & Coverage Gaps

While core backend constraints are thoroughly tested, the following frontend-enforced rules lack automated pytest coverage (they are verified via Playwright browser scripts):

| Rule ID | Rule Description | Enforcement Layer | Automated Test Status | Why Uncovered in pytest |
|---|---|---|---|---|
| `RULE-001` (Cap) | Squad maximum 25 players | Frontend JS (`series.js:5188`) | **No pytest** (Tested in Playwright) | Server accepts up to 30 players; 25-player cap exists exclusively in client JavaScript (GAP-002). |
| `RULE-002` | Mandatory Wicket-Keeper requirement | Frontend JS (`series.js:5251`) | **No pytest** (Tested in Playwright) | Server API lacks role-inspection logic; wicketkeeper requirement enforced purely in client JS (GAP-002). |
| `RULE-011` | Real-time Squad Mix calculation | Frontend JS (`series.js`) | **No pytest** (Tested in Playwright) | Visual UI balance computation runs entirely in browser memory. |

---

## 18.4 Complete Traceability Matrix

The following matrix establishes strict bidirectional traceability from requirements to tests across the entire application stack:

| Requirement ID | Functional Scope | UI Page | DOM Elements / Controls | JS / Python Functions | API Route | Database Table / Entity | Enforced Business Rule | Automated Test Function |
|---|---|---|---|---|---|---|---|---|
| `FR-01-01` | Fan Registration | `signup.html` | `#signupForm`, `#email`, `#password` | `handleSignup()`, `register_fan()` | `POST /api/register` | `users`, `sessions` | `RULE-005`, `RULE-006` | `test_registration_validation` |
| `FR-01-02` | User Authentication | `login.html` | `#loginForm`, `#loginBtn` | `handleLogin()`, `authenticate_user()` | `POST /api/login` | `users`, `sessions` | `RULE-006`, `RULE-007` | `test_login_authentication_and_session` |
| `FR-01-03` | Roster Browsing | `players.html` | `#rosterGrid`, `#searchInput`, `#teamFilter` | `loadPlayers()`, `get_players()` | `GET /api/players` | `Players`, `Team` | `RULE-003` | `test_fan_cannot_mutate_players_or_teams` |
| `FR-01-04` | Tournament Discovery | `series.html` | `#seriesGrid`, `.series-card` | `loadSeries()`, `get_series()` | `GET /api/series` | `Series`, `SeriesTeams` | Public Read | `test_final_squad_public_visibility` |
| `FR-01-05` | Final Squad Inspection | `series.html` | `#squadViewModal`, `.act-view-squad` | `openViewSquadModal()`, `get_squad()` | `GET /api/series/<sid>/squad` | `SquadSubmission`, `SeriesSquadPlayers` | `RULE-004` | `test_final_squad_public_visibility` |
| `FR-02-01` | Manager Onboarding | `register-manager.html` | `#mgrForm`, `#tokenInput` | `verifyToken()`, `accept_invitation()` | `POST /api/invitations/accept` | `invitations`, `users` | `RULE-008`, `RULE-009` | `test_invitation_lifecycle` |
| `FR-02-02` | Squad Drafting | `series.html` | `#squadSelectModal`, `.btn-save-draft` | `saveDraftSquad()`, `save_squad()` | `POST /api/series/<sid>/squad` | `SquadSubmission`, `SeriesSquadPlayers` | `RULE-001`, `RULE-003` | `test_draft_squad_privacy` |
| `FR-02-03` | Squad Finalization | `series.html` | `#squadSelectModal`, `.btn-finalize` | `finalizeSquad()`, `save_squad()` | `POST /api/series/<sid>/squad` | `SquadSubmission`, `trg_squad_not_locked` | `RULE-001`, `RULE-002`, `RULE-004` | `test_squad_validation_and_lock_guards` |
| `FR-02-04` | Player Roster Mgmt | `players.html` | `#playerModal`, `#savePlayerBtn` | `savePlayer()`, `save_player()` | `POST /api/players`, `PUT /api/players/<id>` | `Players` | `RULE-003` | `test_manager_team_boundary_enforcement` |
| `FR-03-01` | Franchise Management | `admin.html` | `#teamsTable`, `#teamModal` | `saveTeam()`, `deleteTeam()` | `POST /api/teams`, `DELETE /api/teams/<id>` | `Team` | `RULE-010` | `test_team_deletion_cascade_lock` |
| `FR-03-02` | Tournament Creation | `admin.html` | `#seriesModal`, `#saveSeriesBtn` | `saveSeries()`, `create_series()` | `POST /api/series` | `Series`, `SeriesTeams` | Min 2 Teams | Manual / Scripted |
| `FR-03-03` | Manager Invitation | `admin.html` | `#inviteModal`, `#generateInviteBtn` | `sendInvite()`, `create_invitation()` | `POST /api/admin/invite` | `invitations` | `RULE-008`, `RULE-009` | `test_invitation_lifecycle` |
| `FR-03-04` | Manager Revocation | `admin.html` | `#revokeBtn`, `#deleteMgrBtn` | `revokeInvite()`, `delete_manager()` | `POST /api/admin/invitations/<id>/revoke` | `invitations`, `users` | `RULE-009` | `test_invitation_revocation` |
"""

with open('dossier_work/part_18.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_18.md successfully, length:", len(content))
