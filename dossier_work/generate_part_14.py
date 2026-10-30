# -*- coding: utf-8 -*-
"""
Generates Part 14: States and Message Catalogue
"""

content = r"""# PART 14: States and Message Catalogue

This part catalogs every state transition across the system lifecycle, provides a comprehensive register of all user-visible notifications (toasts, alerts, confirmation dialogs, empty states, loading indicators), and documents the complete backend HTTP error dictionary.

---

## 14.1 System State Machines

The Cricket Team & Player Registry System is governed by three primary state machines: Tournament Squad Lifecycle, Manager Invitation Lifecycle, and User Session Lifecycle.

### 14.1.1 Tournament Squad Submission State Machine

The squad selection engine maintains state per `(series_id, team_id)` tuple in the `SquadSubmission` table.

```mermaid
stateDiagram-v2
    [*] --> Pending: Team Added to Series (SeriesTeams)
    Pending --> Draft: Manager clicks "Pick Squad" & Saves Draft (0-25 Players)
    Pending --> Final: Manager Finalizes Squad directly (11-25 Players, >=1 WK)
    Draft --> Draft: Manager modifies player selection & re-saves Draft
    Draft --> Final: Manager clicks "Finalize & Lock Squad" (11-25 Players, >=1 WK)
    Final --> [*]: PERMANENT LOCK (Trigger trg_squad_not_locked blocks updates/deletes)
```

#### State Transition Matrix:

| Current State | Event / Trigger | Preconditions | Target State | DB Mutations | UI Representation |
|---|---|---|---|---|---|
| `pending` (No row in `SquadSubmission`) | Save Draft | Authenticated Manager (`team_id`); `0 <= count <= 25` | `draft` | `INSERT INTO SquadSubmission (status='draft')`; Synchronize `SeriesSquadPlayers` | Badge: "Draft Squad" (`.badge-warning`); Button: "Edit Squad" (amber/green) |
| `pending` | Finalize Squad | Authenticated Manager (`team_id`); `11 <= count <= 25`; `cntWk >= 1` | `final` | `INSERT INTO SquadSubmission (status='final')`; Synchronize `SeriesSquadPlayers` | Badge: "Final Squad Locked" (`.badge-success`); Button: "View Squad" (blue); Edits disabled |
| `draft` | Update Draft | Authenticated Manager (`team_id`); `0 <= count <= 25` | `draft` | `UPDATE SquadSubmission SET submitted_at=CURRENT_TIMESTAMP`; Resync `SeriesSquadPlayers` | Unchanged draft badge; updated player count |
| `draft` | Finalize Squad | Authenticated Manager (`team_id`); `11 <= count <= 25`; `cntWk >= 1` | `final` | `UPDATE SquadSubmission SET status='final', submitted_at=CURRENT_TIMESTAMP`; Resync `SeriesSquadPlayers` | Badge: "Final Squad Locked" (`.badge-success`); Button: "View Squad" |
| `final` | Any edit or delete attempt | Any role (Fan, Manager, Admin) | `final` (REJECTED) | **BLOCKED BY TRIGGER** `trg_squad_not_locked` -> `RAISE(ABORT, 'Squad is finalized and locked')` | Modal cannot open in edit mode; submit button disabled or hidden |

---

### 14.1.2 Manager Invitation State Machine

Manager onboarding is controlled by cryptographically secure invitation tokens stored in the `invitations` table.

```mermaid
stateDiagram-v2
    [*] --> Pending: Admin issues invitation (POST /api/admin/invite)
    Pending --> Accepted: Candidate registers (POST /api/invitations/accept within 3 days)
    Pending --> Revoked: Admin revokes invitation (POST /api/admin/invitations/<id>/revoke)
    Pending --> Expired: Clock exceeds expires_at (CURRENT_TIMESTAMP > created_at + 3 days)
    Accepted --> [*]: Manager account active in users table
    Revoked --> [*]: Terminal state; token unusable
    Expired --> [*]: Terminal state; token unusable
```

#### State Transition Matrix:

| Current State | Event / Action | Actor | Target State | Database Mutation | Business Outcome |
|---|---|---|---|---|---|
| `None` | Admin invites email for Team X | Admin | `pending` | `INSERT INTO invitations (team_id, email, token_hash, status='pending', expires_at=NOW+3d)` | Unique constraint enforces max 1 pending invite per team |
| `pending` | Candidate submits registration | Candidate | `accepted` | `UPDATE invitations SET status='accepted', accepted_at=NOW WHERE id=? AND status='pending'`; `INSERT INTO users (role='manager')` | Account created; team manager slot filled; session established |
| `pending` | Admin clicks Revoke | Admin | `revoked` | `UPDATE invitations SET status='revoked' WHERE id=? AND status='pending'` | Token invalid; candidate receives error on attempt |
| `pending` | 72 hours elapse | System (Temporal) | `expired` | Evaluated at query time: `expires_at < CURRENT_TIMESTAMP` | Candidate receives "Invitation has expired" message |

---

### 14.1.3 User Session State Machine

User sessions are tracked via SHA-256 token hashes in the `sessions` table with sliding window expiration.

```mermaid
stateDiagram-v2
    [*] --> Active: Login or Registration (POST /api/login or /api/register)
    Active --> Active_Renewed: API request made when lastSeen > 1 hour old
    Active --> Logged_Out: User clicks Sign Out (POST /api/logout)
    Active --> Expired: Inactivity > 7 days (CURRENT_TIMESTAMP > expires_at)
    Active_Renewed --> Logged_Out: User clicks Sign Out
    Active_Renewed --> Expired: Inactivity > 7 days
    Logged_Out --> [*]: Token deleted from DB & localStorage
    Expired --> [*]: Rejected with HTTP 401; localStorage cleared
```

---

## 14.2 User-Visible Message Catalogue

The following tables document every message string displayed to users across the frontend client application.

### 14.2.1 Toast Notifications (`showToast(msg, type)`)

| Notification Text | Type | Trigger Condition | Originating Source File |
|---|---|---|---|
| `"Account created successfully!"` | `success` | Successful registration on `signup.html` | `signup.html:112` |
| `"Passwords do not match"` | `error` | Confirm password mismatch in client | `signup.html:84`, `profile.js:142` |
| `"Password must be at least 8 characters long"` | `error` | Password length < 8 validation failure | `signup.html:88`, `profile.js:146` |
| `"Please enter a valid email address"` | `error` | Regex format check failure on email input | `signup.html:79`, `login.html:64` |
| `"Draft squad saved successfully"` | `success` | Successful draft save in `#squadSelectModal` | `series.js:5220` |
| `"Squad finalized and locked permanently"` | `success` | Successful final squad submission | `series.js:5245` |
| `"A minimum of 11 players is required to finalize squad"` | `error` | Clicking finalize with < 11 players picked | `series.js:5203` |
| `"Squad limit reached (25 players maximum)"` | `warning` | Attempting to select a 26th player | `series.js:5188` |
| `"Squad must include at least one wicket-keeper"` | `error` | Finalize clicked with 0 wicketkeepers selected | `series.js:5251` |
| `"Player created successfully"` | `success` | Successful player creation via modal | `players.js:412` |
| `"Player updated successfully"` | `success` | Successful player update via modal | `players.js:450` |
| `"Player deleted successfully"` | `success` | Confirmed deletion of a player | `players.js:485` |
| `"Team created successfully"` | `success` | Successful team creation via admin panel | `teams.js:210` |
| `"Team updated successfully"` | `success` | Successful team modification | `teams.js:235` |
| `"Team deleted successfully"` | `success` | Successful team deletion | `teams.js:260` |
| `"Tournament series created successfully"` | `success` | Successful series creation | `series.js:310` |
| `"Tournament series deleted successfully"` | `success` | Successful series deletion | `series.js:345` |
| `"Invitation link copied to clipboard"` | `info` | Admin clicks copy invitation link | `admin.js:512` |
| `"Invitation revoked successfully"` | `success` | Admin revokes pending manager invitation | `admin.js:540` |
| `"Manager removed successfully"` | `success` | Admin removes active team manager | `admin.js:582` |
| `"Profile updated successfully"` | `success` | User updates full name in profile | `profile.js:98` |
| `"Password updated successfully"` | `success` | User successfully changes password | `profile.js:160` |
| `"Avatar uploaded successfully"` | `success` | User uploads custom profile photo | `profile.js:215` |
| `"Avatar removed successfully"` | `info` | User reverts profile photo to default | `profile.js:238` |
| `"Failed to fetch data. Please check connection."` | `error` | Global fetch network error caught | `app.js (client helper)` |

---

### 14.2.2 Modal Confirmation Dialogs

| Modal Dialog Title | Confirmation Prompt Text | Action Target | Originating File |
|---|---|---|---|
| `"Delete Player"` | `"Are you sure you want to delete this player? This action cannot be undone."` | Permanently deletes player from `Players` | `players.js:475` |
| `"Delete Team"` | `"Are you sure you want to delete this team? All associated data will be checked."` | Deletes team from `Team` | `teams.js:252` |
| `"Delete Tournament Series"` | `"Are you sure you want to delete this series? Squads and assignments will be removed."` | Deletes series from `Series` | `series.js:338` |
| `"Finalize Squad Submission"` | `"Are you sure you want to finalize this squad? Once finalized, the squad is locked permanently and cannot be edited."` | Transitions squad status to `final` | `series.js:5230` |
| `"Revoke Invitation"` | `"Are you sure you want to revoke this invitation? The candidate will no longer be able to register."` | Sets status to `revoked` | `admin.js:532` |
| `"Remove Manager"` | `"Are you sure you want to remove this manager? The team will become vacant."` | Deletes manager account | `admin.js:574` |

---

### 14.2.3 Empty States

| Page / Container | Empty State Condition | Visual Illustration / Icon | Displayed Heading & Message | Call to Action |
|---|---|---|---|---|
| `players.html` (Roster Grid) | No players match search/filters or 0 players in team | Cricket bat & ball illustration | `"No Players Found"`<br>`"No players match your selected filters. Try clearing your search."` | Button: `"Clear Filters"` |
| `series.html` (Series Grid) | Zero series configured in system | Trophy outline SVG | `"No Tournaments Scheduled"`<br>`"There are currently no active or upcoming tournaments registered."` | Admin only: `"+ Create Series"` |
| `admin.html` (Managers Tab) | No pending invitations exist | Envelope open outline | `"No Pending Invitations"`<br>`"All team managers are currently active or unassigned."` | Button: `"+ Invite Manager"` |
| `admin.html` (Audit Log) | Zero log entries (empty table) | Clipboard check outline | `"No Audit Records"`<br>`"System activities will appear here as actions occur."` | None |
| `#squadViewModal` | Squad has not been submitted or finalized | Shield question outline | `"Squad Not Yet Finalized"`<br>`"The team manager has not yet submitted the final tournament squad."` | None |

---

## 14.3 Backend HTTP Error Catalogue

The backend API standardizes error responses in the format:
```json
{
  "error": "Descriptive human-readable error message"
}
```

Below is the exhaustive catalogue of all HTTP status codes, error payloads, and trigger conditions emitted across `app.py` and `rbac.py`.

### 14.3.1 Client Error Responses (HTTP 400 Bad Request)

| Error Message (`error` string) | Originating Route / Function | Trigger Condition |
|---|---|---|
| `"Missing required fields"` | `POST /api/register`, `POST /api/teams`, `POST /api/players` | Request JSON payload lacks mandatory keys (e.g. `email`, `name`, `team_id`) |
| `"An account with this email already exists"` | `rbac.py:register_fan`, `POST /api/admin/invite` | Email address already present in `users` table |
| `"Password must be at least 8 characters long"` | `rbac.py:register_fan`, `POST /api/auth/password` | Supplied password string has `len(password) < 8` |
| `"Invalid email address"` | `rbac.py:register_fan`, `POST /api/contact` | Email string fails regular expression verification |
| `"Invalid invitation token"` | `GET /api/invitations/verify`, `POST /api/invitations/accept` | Token hash not found in `invitations` table |
| `"Invitation has expired"` | `GET /api/invitations/verify` | Current server timestamp exceeds `invitations.expires_at` |
| `"Invitation has been revoked"` | `GET /api/invitations/verify` | Target invitation has `status == 'revoked'` |
| `"Invitation has already been accepted"` | `POST /api/invitations/accept` | Target invitation has `status == 'accepted'` |
| `"Team already has an active manager"` | `POST /api/admin/invite` | Team is already bound to an active user with `role = 'manager'` |
| `"A pending invitation already exists for this team"` | `POST /api/admin/invite` | Team already has an unexpired invitation with `status = 'pending'` |
| `"A minimum of 11 players is required to finalize the squad"` | `POST /api/series/<sid>/squad` | Submit type is `final` but `len(player_ids) < 11` |
| `"Too many players selected"` | `POST /api/series/<sid>/squad` | Server-side cap exceeded (`len(player_ids) > 30`) |
| `"Selected players do not belong to the specified team"` | `POST /api/series/<sid>/squad` | One or more player IDs belong to a different `team_id` |
| `"Squad is finalized and locked"` | `POST /api/series/<sid>/squad` | Trigger `trg_squad_not_locked` aborts modification |
| `"Cannot delete team: players or tournament series are assigned to this team"` | `DELETE /api/teams/<id>` | Team deletion blocked due to foreign key dependencies |
| `"Cannot delete player: player is included in a tournament squad"` | `DELETE /api/players/<id>` | Player exists in `SeriesSquadPlayers` table |
| `"Cannot delete series: finalized squads exist for this tournament"` | `DELETE /api/series/<id>` | Tournament deletion blocked by finalized squad submissions |
| `"Current password is incorrect"` | `POST /api/auth/password` | Provided current password fails Werkzeug password hash check |
| `"Invalid image format"` | `POST /api/uploads/<type>` | Uploaded file fails Pillow image verification or has forbidden extension |
| `"File size exceeds limit (5MB)"` | `POST /api/uploads/<type>` | Uploaded payload size exceeds 5,242,880 bytes |
| `"Invalid JSON payload"` | Global Request Handler | Request `Content-Type: application/json` contains malformed JSON syntax |

---

### 14.3.2 Authentication & Authorization Errors (HTTP 401 & 403)

| Status Code | Error Message (`error` string) | Originating Function | Trigger Condition |
|---|---|---|---|
| `401 Unauthorized` | `"Missing or invalid authorization token"` | `rbac.py:require_auth` | Request header lacks `Authorization: Bearer <token>` or format is invalid |
| `401 Unauthorized` | `"Session has expired or is invalid"` | `rbac.py:require_auth` | Token hash not found in `sessions` or `expires_at < CURRENT_TIMESTAMP` |
| `401 Unauthorized` | `"Invalid email or password"` | `rbac.py:authenticate_user` | User email not found or password hash does not match |
| `403 Forbidden` | `"Administrator privileges required"` | `rbac.py:require_role('admin')` | Authenticated user has role `fan` or `manager` accessing admin endpoint |
| `403 Forbidden` | `"Managers can only create/edit players for their own team"` | `app.py:save_player` | Manager attempts to create or edit player with `team_id != current_user.team_id` |
| `403 Forbidden` | `"Managers can only manage squads for their own team"` | `app.py:save_squad` | Manager attempts to submit squad for a `team_id` not belonging to them |
| `403 Forbidden` | `"This draft squad is private to the team manager"` | `app.py:get_squad` | Fan or other team manager requests squad in `draft` status |
| `403 Forbidden` | `"Account configuration error: no team assigned"` | `rbac.py:authenticate_user` | Manager account exists but has `team_id = NULL` |

---

### 14.3.3 Resource Not Found Errors (HTTP 404 Not Found)

| Status Code | Error Message (`error` string) | Trigger Condition |
|---|---|---|
| `404 Not Found` | `"Team not found"` | Target team ID does not exist in `Team` table |
| `404 Not Found` | `"Player not found"` | Target player ID does not exist in `Players` table |
| `404 Not Found` | `"Series not found"` | Target series ID does not exist in `Series` table |
| `404 Not Found` | `"User not found"` | Target user ID does not exist in `users` table |
| `404 Not Found` | `"Page not found"` | Static file request does not match any HTML asset |

---

### 14.3.4 Rate Limiting & Server Errors (HTTP 429 & 500)

| Status Code | Error Message (`error` string) | Trigger Condition |
|---|---|---|
| `429 Too Many Requests` | `"Rate limit exceeded. Please wait before retrying."` | In-memory limiter detects > 5 failed logins / min or > 3 contact messages / min |
| `500 Internal Server Error` | `"Database lock timeout. Please retry."` | SQLite `sqlite3.OperationalError: database is locked` on write contention |
| `500 Internal Server Error` | `"An unexpected server error occurred"` | Unhandled runtime exception caught by global Flask error handler |
"""

with open('dossier_work/part_14.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_14.md successfully, length:", len(content))
