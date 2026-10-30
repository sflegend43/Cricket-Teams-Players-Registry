# -*- coding: utf-8 -*-
"""
Generates Part 13: Complete End-to-End Workflows (FLOW-001 to FLOW-013)
"""

content = """# PART 13: Complete End-to-End Workflows

This part provides an exhaustive, step-by-step breakdown of all 13 core operational workflows across the Cricket Team & Player Registry System. Each workflow includes actors, triggers, preconditions, full request/response lifecycles, database state changes, error branches, and Mermaid sequence diagrams.

---

## 13.1 Workflow Index

| Workflow ID | Workflow Name | Primary Actors | Target Entities | UI Entry Point | API Endpoints |
|---|---|---|---|---|---|
| `FLOW-001` | Guest to Fan Registration | Unauthenticated Guest | `users`, `sessions` | `signup.html` | `POST /api/register` |
| `FLOW-002` | User Authentication & Session Establishment | Fan, Manager, Admin, Guest | `sessions`, `users` | `login.html` | `POST /api/login` |
| `FLOW-003` | Manager Invitation to Onboarding | Admin, Manager Candidate | `invitations`, `users`, `sessions` | `register-manager.html` | `GET /api/invitations/verify`, `POST /api/invitations/accept` |
| `FLOW-004` | Team Creation, Update & Deletion | System Administrator | `Team`, `Players`, `invitations` | `admin.html` (Teams tab) | `POST /api/teams`, `PUT /api/teams/<id>`, `DELETE /api/teams/<id>` |
| `FLOW-005` | Player Registration, Edit & Portrait Upload | Admin, Team Manager | `Players` | `players.html`, `admin.html` | `POST /api/players`, `PUT /api/players/<id>`, `DELETE /api/players/<id>`, `POST /api/uploads/player` |
| `FLOW-006` | Series Lifecycle & Tournament Management | System Administrator | `Series`, `SeriesTeams`, `Squad` | `series.html`, `admin.html` | `POST /api/series`, `PUT /api/series/<id>`, `DELETE /api/series/<id>` |
| `FLOW-007` | Manager Squad Drafting & Finalization | Team Manager | `Squad`, `SeriesSquadPlayers`, `SquadSubmission` | `series.html` (`#squadSelectModal`) | `GET /api/series/<sid>/squad`, `POST /api/series/<sid>/squad` |
| `FLOW-008` | Public/Fan Squad Inspection | Fan, Manager, Admin, Guest | `Squad`, `SeriesSquadPlayers`, `Players` | `series.html` (`#squadViewModal`) | `GET /api/series/<sid>/squad` |
| `FLOW-009` | User Profile & Password Update | Fan, Manager, Admin | `users` | `profile.html` | `GET /api/auth/profile`, `PUT /api/auth/profile`, `POST /api/auth/password` |
| `FLOW-010` | User Avatar Upload & Removal | Fan, Manager, Admin | `users` | `profile.html` | `POST /api/uploads/avatar`, `DELETE /api/uploads/avatar` |
| `FLOW-011` | Manager Revocation, Reinstatement & Removal | System Administrator | `invitations`, `users` | `admin.html` (Managers tab) | `POST /api/admin/invite`, `POST /api/admin/invitations/<id>/revoke`, `DELETE /api/admin/managers/<id>` |
| `FLOW-012` | Public Contact Message Submission | Unauthenticated Guest, Any User | `contact_messages` | `landing.html`, `index.html` | `POST /api/contact` |
| `FLOW-013` | User Session Logout | Authenticated User | `sessions` | Global Navbar | `POST /api/logout` |

---

## 13.2 Detailed Workflow Specifications

### FLOW-001: Guest to Fan Registration

- **Identifier:** `FLOW-001` [VERIFIED: `signup.html`, `app.py:register`, `rbac.py:register_fan`]
- **Actors:** Unauthenticated Guest (Visitor).
- **Trigger:** Guest clicks "Create Account" or "Sign Up" on `landing.html` or `login.html`.
- **Preconditions:**
  1. Guest does not have an active session or is logged out.
  2. Server is reachable and database is online.
- **Execution Lifecycle:**
  1. **User Action:** Guest navigates to `signup.html`, inputs `fullname` ("Babar Fan"), `email` ("fan@cricket.org"), `password` ("password123"), and `confirm_password` ("password123"). Clicks "Create Fan Account".
  2. **Client Processing (`signup.html`):**
     - Intercepts form submit via `submit` event listener.
     - Performs client validation: checks non-empty inputs, verifies `password === confirmPassword`, checks `password.length >= 6` (Note: UI placeholder says 6, but backend strictly requires 8 - see GAP-001).
     - Renders loading spinner on submit button.
  3. **HTTP Request:**
     ```http
     POST /api/register HTTP/1.1
     Host: 127.0.0.1:5001
     Content-Type: application/json

     {
       "fullname": "Babar Fan",
       "email": "fan@cricket.org",
       "password": "password123"
     }
     ```
  4. **Backend Processing (`app.py:register` -> `rbac.py:register_fan`):**
     - Sanitizes strings via `.strip()`. Checks `len(password) >= 8`. If `< 8`, raises `ApiError('Password must be at least 8 characters long', 400)`.
     - Validates email regex `^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$`.
     - Queries `users` table: `SELECT id FROM users WHERE email = ?`. If row exists, raises `ApiError('An account with this email already exists', 400)`.
     - Hashes password using `werkzeug.security.generate_password_hash(password, method='pbkdf2:sha256:1000000')`.
     - Executes SQL: `INSERT INTO users (fullname, email, password_hash, role, team_id, created_at) VALUES (?, ?, ?, 'fan', NULL, CURRENT_TIMESTAMP)`.
     - Calls `create_session(user_id)`: Generates 32-byte urlsafe token (`secrets.token_urlsafe(32)`), hashes with SHA-256 (`hashlib.sha256(raw_token.encode('utf-8')).hexdigest()`), stores session record in `sessions` table expiring in 7 days (`CURRENT_TIMESTAMP + 7 days`).
     - Appends log record to `audit_log` (`action='REGISTER'`, `entity_type='user'`).
  5. **HTTP Response:**
     ```http
     HTTP/1.1 201 Created
     Content-Type: application/json

     {
       "token": "raw_urlsafe_session_token_string",
       "user": {
         "id": 126,
         "fullname": "Babar Fan",
         "email": "fan@cricket.org",
         "role": "fan",
         "team_id": null,
         "team_name": null,
         "avatar_url": null
       }
     }
     ```
  6. **Client UI Update (`signup.html`):**
     - Stores `token` into `localStorage.setItem('cricketToken', data.token)`.
     - Stores user object into `localStorage.setItem('cricketUser', JSON.stringify(data.user))`.
     - Displays brief success banner/toast: `"Account created successfully!"`.
     - Redirects browser via `window.location.href = 'index.html'`.
- **Postconditions:**
  - New row in `users` with `role = 'fan'` and `team_id = NULL`.
  - New row in `sessions` with hashed token.
  - Browser local storage populated with credentials.
- **Error / Alternate Paths:**
  - *Email already registered:* Backend returns 400 `{"error": "An account with this email already exists"}`. Frontend removes loading state and displays error toast.
  - *Password too short (<8 chars):* Backend returns 400 `{"error": "Password must be at least 8 characters long"}`. Frontend displays backend error message.
  - *Password mismatch in frontend:* Frontend prevents fetch, highlights confirm password input in red, shows toast: `"Passwords do not match"`.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Guest as Unauthenticated Guest
    participant Browser as signup.html (Client)
    participant API as app.py (/api/register)
    participant RBAC as rbac.py (register_fan)
    participant DB as SQLite (cricket_stats.db)

    Guest->>Browser: Enters Full Name, Email, Password
    Guest->>Browser: Clicks "Create Fan Account"
    Browser->>Browser: Validate match & non-empty
    Browser->>API: POST /api/register {fullname, email, password}
    API->>RBAC: register_fan(fullname, email, password)
    RBAC->>DB: SELECT id FROM users WHERE email = ?
    alt Email already exists
        DB-->>RBAC: Row found
        RBAC-->>API: ApiError(400, "Account already exists")
        API-->>Browser: HTTP 400 {"error": "..."}
        Browser-->>Guest: Show error toast
    else Email unique & password valid (>=8)
        RBAC->>RBAC: Hash password (PBKDF2 1M iter)
        RBAC->>DB: INSERT INTO users (role='fan')
        RBAC->>RBAC: Generate 32-byte secret token & SHA-256 hash
        RBAC->>DB: INSERT INTO sessions (token_hash, expires_at)
        RBAC->>DB: INSERT INTO audit_log (action='REGISTER')
        RBAC-->>API: Return (raw_token, user_dict)
        API-->>Browser: HTTP 201 {token, user}
        Browser->>Browser: localStorage.setItem(cricketToken, cricketUser)
        Browser->>Browser: Redirect to index.html
        Browser-->>Guest: Display Fan Dashboard
    end
```

---

### FLOW-002: User Authentication & Session Establishment

- **Identifier:** `FLOW-002` [VERIFIED: `login.html`, `app.py:login`, `rbac.py:authenticate_user`]
- **Actors:** Registered Fan, Team Manager, System Administrator, Unregistered Guest.
- **Trigger:** User accesses `login.html` and enters email and password.
- **Preconditions:**
  1. Account already exists in `users` table.
  2. For Manager: team is assigned; account is not deleted.
- **Execution Lifecycle:**
  1. **User Action:** Enters credentials (e.g. `admin@cricket.org`, `admin123`) and clicks "Sign In".
  2. **Client Processing (`login.html`):** Validates email format, disables submit button, displays "Signing in...".
  3. **HTTP Request:**
     ```http
     POST /api/login HTTP/1.1
     Content-Type: application/json

     {
       "email": "admin@cricket.org",
       "password": "admin123"
     }
     ```
  4. **Backend Processing (`app.py:login` -> `rbac.py:authenticate_user`):**
     - Queries `users` joining `Team` table:
       ```sql
       SELECT u.id, u.fullname, u.email, u.password_hash, u.role, u.team_id,
              t.name as team_name, u.avatar_url
       FROM users u
       LEFT JOIN Team t ON u.team_id = t.id
       WHERE LOWER(u.email) = LOWER(?)
       ```
     - Verifies password with `werkzeug.security.check_password_hash(user['password_hash'], password)`.
     - If user role is `manager`, verifies `team_id` exists.
     - Calls `create_session(user_id)`: writes new hashed token to `sessions`.
     - Logs `LOGIN` event into `audit_log`.
  5. **HTTP Response:**
     ```http
     HTTP/1.1 200 OK
     Content-Type: application/json

     {
       "token": "32_byte_urlsafe_token_string",
       "user": {
         "id": 1,
         "fullname": "System Administrator",
         "email": "admin@cricket.org",
         "role": "admin",
         "team_id": null,
         "team_name": null,
         "avatar_url": null
       }
     }
     ```
  6. **Client Routing (`login.html`):**
     - Saves token and user in `localStorage`.
     - Role-based redirect evaluation:
       - If `user.role === 'admin'` -> `window.location.href = 'admin.html'`.
       - If `user.role === 'manager'` -> `window.location.href = 'series.html'`.
       - If `user.role === 'fan'` -> `window.location.href = 'index.html'`.
- **Error / Alternate Paths:**
  - *Bad credentials:* `ApiError('Invalid email or password', 401)`. Client displays red alert box: `"Invalid email or password"`.
  - *Manager without team:* `ApiError('Account configuration error: no team assigned', 403)`.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor User as Registered User
    participant Browser as login.html
    participant API as app.py (/api/login)
    participant RBAC as rbac.py (authenticate_user)
    participant DB as SQLite (cricket_stats.db)

    User->>Browser: Enters email and password
    Browser->>API: POST /api/login {email, password}
    API->>RBAC: authenticate_user(email, password)
    RBAC->>DB: SELECT * FROM users LEFT JOIN Team WHERE email = ?
    alt User not found OR password hash mismatch
        RBAC-->>API: ApiError(401, "Invalid email or password")
        API-->>Browser: HTTP 401 {"error": "Invalid email or password"}
        Browser-->>User: Show red alert message
    else Authentication successful
        RBAC->>DB: INSERT INTO sessions (token_hash, expires_at)
        RBAC->>DB: INSERT INTO audit_log (action='LOGIN')
        RBAC-->>API: Return token & user payload
        API-->>Browser: HTTP 200 {token, user}
        Browser->>Browser: Save to localStorage (cricketToken, cricketUser)
        alt Role == admin
            Browser->>Browser: Redirect to admin.html
        else Role == manager
            Browser->>Browser: Redirect to series.html
        else Role == fan
            Browser->>Browser: Redirect to index.html
        end
    end
```

---

### FLOW-003: Manager Invitation to Onboarding

- **Identifier:** `FLOW-003` [VERIFIED: `admin.html`, `register-manager.html`, `app.py`, `rbac.py`]
- **Actors:** System Administrator, Manager Candidate.
- **Trigger:** Administrator issues an invitation in Admin Panel; Candidate clicks invitation link or enters token in `register-manager.html?token=...`.
- **Preconditions:**
  1. Target team exists and has no active manager (`WHERE role='manager' AND team_id=X`).
  2. Target team has no unexpired, unrevoked pending invitation.
- **Execution Lifecycle:**
  1. **Admin Action (`admin.html`):** Admin opens Managers tab, selects Team "Australia", inputs candidate email `"manager@australia.cricket"`, clicks "Generate Invitation Link".
  2. **Admin API Call:**
     - `POST /api/admin/invite` with Bearer token.
     - Backend generates 32-byte secret `invitation_token`, stores SHA-256 hash in `invitations` with `expires_at = CURRENT_TIMESTAMP + 3 days`.
     - Returns `{invitation_link: "register-manager.html?token=RAW_TOKEN"}`.
  3. **Candidate Verification (`register-manager.html`):**
     - Candidate opens `register-manager.html?token=RAW_TOKEN`.
     - Frontend extracts `token` from URL search parameters.
     - Executes `GET /api/invitations/verify?token=RAW_TOKEN`.
     - Server hashes query token, checks: `status == 'pending'`, `expires_at > CURRENT_TIMESTAMP`.
     - Returns `{valid: true, email: "manager@australia.cricket", team_id: 2, team_name: "Australia"}`.
     - UI auto-populates read-only Team and Email fields.
  4. **Candidate Submission:**
     - Candidate inputs Full Name ("Pat Cummins") and Password ("cummins2026"). Clicks "Complete Registration".
  5. **Acceptance API Call:**
     - `POST /api/invitations/accept` with payload `{token, fullname, password}`.
     - Backend verifies token atomically:
       ```sql
       UPDATE invitations
       SET status = 'accepted', accepted_at = CURRENT_TIMESTAMP
       WHERE id = ? AND status = 'pending'
       ```
     - Inserts new user: `INSERT INTO users (fullname, email, password_hash, role='manager', team_id=?)`.
     - Auto-creates active session token.
  6. **Client UI Update:**
     - Saves token and user in `localStorage`.
     - Redirects directly to `series.html`.
- **Error / Alternate Paths:**
  - *Expired Token (>3 days):* Verification returns `{"valid": false, "error": "Invitation has expired"}`. Form is disabled.
  - *Revoked Token:* Verification returns `{"valid": false, "error": "Invitation has been revoked"}`.
  - *Team Already Managed:* Returns 400 `"Team already has an active manager"`.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Admin as System Administrator
    actor Candidate as Manager Candidate
    participant AdminUI as admin.html
    participant MgrUI as register-manager.html
    participant API as app.py
    participant DB as SQLite (cricket_stats.db)

    Admin->>AdminUI: Selects Team & enters Email
    AdminUI->>API: POST /api/admin/invite (Bearer AdminToken)
    API->>DB: Check unique manager & pending invites
    API->>DB: INSERT INTO invitations (token_hash, 3-day expiry)
    API-->>AdminUI: Return raw invitation URL
    Admin->>Candidate: Sends registration link out-of-band

    Candidate->>MgrUI: Opens register-manager.html?token=XYZ
    MgrUI->>API: GET /api/invitations/verify?token=XYZ
    API->>DB: SELECT * FROM invitations WHERE token_hash = ?
    API-->>MgrUI: Return {valid: true, team_name, email}
    MgrUI->>MgrUI: Lock email & team; enable name/password inputs

    Candidate->>MgrUI: Submits fullname & password
    MgrUI->>API: POST /api/invitations/accept {token, fullname, password}
    API->>DB: UPDATE invitations SET status='accepted' WHERE status='pending'
    API->>DB: INSERT INTO users (role='manager', team_id)
    API->>DB: INSERT INTO sessions (token_hash)
    API-->>MgrUI: HTTP 201 {token, user}
    MgrUI->>MgrUI: Set localStorage; redirect to series.html
    MgrUI-->>Candidate: Opens Series Management Dashboard
```

---

### FLOW-004: Team Creation, Update & Deletion

- **Identifier:** `FLOW-004` [VERIFIED: `admin.html`, `teams.js`, `app.py:teams`]
- **Actors:** System Administrator (`role='admin'`).
- **Trigger:** Admin clicks "+ New Team" or Edit/Delete on Teams table in `admin.html`.
- **Preconditions:** Admin bearer token present in request header.
- **Execution Lifecycle:**
  1. **Create Team:**
     - Admin inputs Team Name ("Ireland"), Short Code ("IRE"), selects Flag / Country Code ("ie").
     - Optional: Uploads custom flag graphic via `POST /api/uploads/flag` (Pillow validated, saved to `images/uploads/flags/`).
     - Frontend submits `POST /api/teams` `{name: "Ireland", code: "IRE", flag_url: "..."}`.
     - Backend executes `INSERT INTO Team (name, code, flag_url) VALUES (?, ?, ?)`.
     - Audit log logs `CREATE_TEAM`.
  2. **Update Team:**
     - Admin modifies team attributes in `#teamModal`.
     - Submits `PUT /api/teams/<id>`.
     - Backend updates `Team` record.
  3. **Delete Team (Strict Cascade Lock):**
     - Admin clicks Delete button for team ID `t_id`. Confirms dialog.
     - Frontend submits `DELETE /api/teams/<id>`.
     - Backend executes dependency check:
       ```sql
       SELECT COUNT(*) FROM Players WHERE team_id = ?
       SELECT COUNT(*) FROM SeriesTeams WHERE team_id = ?
       SELECT COUNT(*) FROM users WHERE team_id = ?
       ```
     - If any count > 0: rejects with `ApiError('Cannot delete team: players or tournament series are assigned to this team', 400)`.
     - If all counts == 0: executes `DELETE FROM Team WHERE id = ?`.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Admin as System Administrator
    participant UI as admin.html (Teams Tab)
    participant API as app.py (/api/teams)
    participant DB as SQLite (cricket_stats.db)

    Admin->>UI: Clicks "Delete Team" on empty team
    UI->>Admin: Displays confirmation modal
    Admin->>UI: Confirms deletion
    UI->>API: DELETE /api/teams/11 (Bearer AdminToken)
    API->>API: require_role('admin')
    API->>DB: Check dependent Players, SeriesTeams, and users
    alt Has linked players or series
        DB-->>API: Count > 0
        API-->>UI: HTTP 400 {"error": "Cannot delete team: ..."}
        UI-->>Admin: Show error toast
    else No linked dependencies
        DB-->>API: Count == 0
        API->>DB: DELETE FROM Team WHERE id = 11
        API->>DB: INSERT INTO audit_log (action='DELETE_TEAM')
        API-->>UI: HTTP 200 {"message": "Team deleted successfully"}
        UI->>UI: Re-fetch teams list & update UI table
        UI-->>Admin: Show success toast
    end
```

---

### FLOW-005: Player Registration, Edit & Portrait Upload

- **Identifier:** `FLOW-005` [VERIFIED: `players.html`, `players.js`, `media.py`, `app.py`]
- **Actors:** System Administrator (global), Team Manager (scoped to own `team_id`).
- **Trigger:** User clicks "+ Add Player" or "Edit" on player card in `players.html` or `admin.html`.
- **Preconditions:**
  1. Authenticated as Admin or Manager.
  2. For Manager: target player's `team_id` must match `current_user.team_id`.
- **Execution Lifecycle:**
  1. **Input Metadata:** User opens modal `#playerModal`. Enters Name ("Shaheen Afridi"), selects Team (locked for Manager, dropdown for Admin), Role (`Bowler`), Batting Style (`Left Handed Bat`), Bowling Style (`Left Arm Fast`).
  2. **Image Upload (Optional):**
     - User selects local image file (`shaheen.jpg`).
     - Client calls `POST /api/uploads/player` as multipart form data.
     - Backend (`media.py:save_upload`):
       - Validates MIME type and magic bytes via Pillow (`Image.open`).
       - Converts RGBA/P to RGB if JPEG.
       - Strips EXIF metadata.
       - Generates UUID4 filename: `images/uploads/players/<uuid>.webp`.
       - Returns `{url: "/images/uploads/players/<uuid>.webp"}`.
     - Client sets returned URL into hidden input `avatar_url`.
  3. **Submit Player Data:**
     - Submits `POST /api/players` or `PUT /api/players/<id>`.
     - Backend verifies authorization:
       ```python
       if current_user['role'] == 'manager' and data.get('team_id') != current_user['team_id']:
           raise ApiError('Managers can only create/edit players for their own team', 403)
       ```
     - Executes `INSERT INTO Players (...)` or `UPDATE Players SET ...`.
     - Returns HTTP 201 / HTTP 200 with updated player object.
  4. **Client UI Update:**
     - Closes modal. Refreshes player roster grid. Displays success toast.
- **Error / Alternate Paths:**
  - Manager attempts to assign player to another team: Backend returns 403 Forbidden.
  - Image file invalid / malicious SVG: Backend rejects with 400 `"Invalid image format"`.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Mgr as Team Manager
    participant UI as players.html
    participant Media as media.py (/api/uploads/player)
    participant API as app.py (/api/players)
    participant DB as SQLite (cricket_stats.db)

    Mgr->>UI: Selects player portrait file (.png/.jpg)
    UI->>Media: POST /api/uploads/player (multipart/form-data)
    Media->>Media: Pillow verification & strip EXIF
    Media->>Media: Save to images/uploads/players/{uuid}.webp
    Media-->>UI: HTTP 200 {"url": "/images/uploads/players/uuid.webp"}

    Mgr->>UI: Fills role, styles & clicks "Save Player"
    UI->>API: POST /api/players {name, team_id, playerRole, avatar_url...}
    API->>API: Verify current_user.role == 'manager' AND team_id == current_user.team_id
    API->>DB: INSERT INTO Players (name, team_id, playerRole, ...)
    API->>DB: INSERT INTO audit_log (action='CREATE_PLAYER')
    API-->>UI: HTTP 201 {id: 251, name: "...", ...}
    UI->>UI: Re-render player card grid
    UI-->>Mgr: Display success notification
```

---

### FLOW-006: Series Lifecycle & Tournament Management

- **Identifier:** `FLOW-006` [VERIFIED: `series.html`, `series.js`, `app.py:series`]
- **Actors:** System Administrator (`role='admin'`).
- **Trigger:** Admin clicks "+ Create Series" on `series.html` or `admin.html`.
- **Preconditions:** Authenticated as Admin.
- **Execution Lifecycle:**
  1. **Data Entry:** Admin inputs Series Name ("ICC Champions Trophy 2026"), Host Country ("Pakistan"), selects Participating Teams (e.g. Teams 1, 2, 3, 4).
  2. **HTTP Request:**
     ```http
     POST /api/series HTTP/1.1
     Authorization: Bearer <AdminToken>
     Content-Type: application/json

     {
       "name": "ICC Champions Trophy 2026",
       "host_country": "Pakistan",
       "team_ids": [1, 2, 3, 4]
     }
     ```
  3. **Backend Processing (`app.py:create_series`):**
     - Verifies Admin role. Validates `len(team_ids) >= 2`.
     - Transaction begins:
       - `INSERT INTO Series (name, host_country, created_at) VALUES (?, ?, CURRENT_TIMESTAMP)`.
       - For each `team_id` in `team_ids`:
         - `INSERT INTO SeriesTeams (series_id, team_id) VALUES (?, ?)`.
       - Commits transaction.
  4. **HTTP Response:** HTTP 201 Created with `{id: 130, name: "...", teams: [...]}`.
  5. **Client UI Update:** Refreshes series grid. Tournament card renders with team flags, host country badge, and "Manage / View Squads" actions.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Admin as System Administrator
    participant UI as series.html
    participant API as app.py (/api/series)
    participant DB as SQLite (cricket_stats.db)

    Admin->>UI: Fills Series Name, Host Country & picks 4 Teams
    Admin->>UI: Clicks "Create Tournament"
    UI->>API: POST /api/series {name, host_country, team_ids: [1,2,3,4]}
    API->>API: require_role('admin')
    API->>DB: BEGIN IMMEDIATE
    API->>DB: INSERT INTO Series (name, host_country)
    loop For each team in team_ids
        API->>DB: INSERT INTO SeriesTeams (series_id, team_id)
    end
    API->>DB: COMMIT
    API-->>UI: HTTP 201 {id: 130, name: "...", teams: [...]}
    UI->>UI: Append new tournament card to DOM
    UI-->>Admin: Show success notification
```

---

### FLOW-007: Manager Squad Drafting & Finalization

- **Identifier:** `FLOW-007` [VERIFIED: `series.html`, `series.js`, `app.py:save_squad`]
- **Actors:** Team Manager (`role='manager'`).
- **Trigger:** Manager clicks "Pick Squad" or "Edit Squad" button on a series card where their team is participating.
- **Preconditions:**
  1. Manager is logged in with valid `cricketToken`.
  2. Manager's team is registered in `SeriesTeams` for this series.
  3. Squad submission status is not `final` (`is_locked = 0`).
- **Execution Lifecycle:**
  1. **Open Modal:**
     - Clicking "Pick Squad" triggers `openSquadSelectModal(seriesId, teamId)`.
     - Client calls `GET /api/series/<sid>/squad?team_id=<tid>`.
     - Client calls `GET /api/teams/<tid>/players`.
     - Modal `#squadSelectModal` opens with two-column split layout: Available Roster (left) vs Squad Summary & Live Distribution (right).
  2. **Player Selection & Live Calculations:**
     - Manager clicks player cards to pick/unpick.
     - Client maintains in-memory `Set` of selected player IDs.
     - Dynamic calculations execute on every click:
       - Total count: `selected.size` (displays e.g. "15 / 25 Selected").
       - Role breakdown: Batsmen, Bowlers, All-Rounders, Wicket-Keepers.
       - Balance Remainder: `Math.max(0, 11 - (wk + bat + bowl + ar))`.
       - Wicket-Keeper warning card: renders `.warn` border if `cntWk == 0`.
       - Max limit check: blocks picking > 25 players.
  3. **Action Choice: Save as Draft vs Finalize Submission:**
     - **Path A: Save Draft (`submit_type: "draft"`):**
       - Permits any player count between 0 and 25.
       - Submits `POST /api/series/<sid>/squad` with `{team_id, player_ids, submit_type: "draft"}`.
       - Server upserts `SquadSubmission` with `status = 'draft'`.
       - Synchronizes `SeriesSquadPlayers` (deletes removed, inserts new).
       - Shows toast: `"Draft squad saved successfully"`.
     - **Path B: Finalize Squad (`submit_type: "final"`):**
       - Client verifies: `selected.size >= 11` AND `cntWk >= 1`.
       - Submits `POST /api/series/<sid>/squad` with `{team_id, player_ids, submit_type: "final"}`.
       - Server verifies: `len(player_ids) >= 11` and `len(player_ids) <= 30`.
       - Server executes atomic transaction:
         ```sql
         INSERT INTO SquadSubmission (series_id, team_id, status, submitted_by, submitted_at)
         VALUES (?, ?, 'final', ?, CURRENT_TIMESTAMP)
         ON CONFLICT(series_id, team_id) DO UPDATE SET
           status='final', submitted_by=excluded.submitted_by, submitted_at=excluded.submitted_at;
         ```
       - Database trigger `trg_squad_not_locked` verifies status was not previously locked.
       - Database trigger `trg_squad_player_in_team` verifies all player IDs belong to `team_id`.
       - Replaces rows in `SeriesSquadPlayers`.
  4. **Post-Finalization UI State:**
     - Server returns `{message: "Squad finalized and locked", status: "final"}`.
     - Client closes modal.
     - Series card action button transitions from "Pick Squad" (green) to "View Squad" (blue).
     - Status badge updates to "Final Squad Locked" (`.badge-success`).
     - "Edit Squad" button is disabled / hidden for this manager.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Mgr as Team Manager
    participant UI as series.html (#squadSelectModal)
    participant API as app.py (/api/series/S/squad)
    participant DB as SQLite (cricket_stats.db)

    Mgr->>UI: Clicks "Pick Squad" on Tournament Card
    UI->>API: GET /api/series/1/squad?team_id=1
    API->>DB: Query SquadSubmission & SeriesSquadPlayers
    DB-->>API: Return existing draft or empty
    API-->>UI: Squad data loaded
    UI->>UI: Render 25 available players with toggle cards

    loop Player Selection
        Mgr->>UI: Clicks Player Card (Toggle)
        UI->>UI: Update counts, role pills & remainder
        UI->>UI: Check WK >= 1, Min >= 11, Max <= 25
    end

    Mgr->>UI: Clicks "Finalize & Lock Squad"
    UI->>UI: Client Guard: verify count >= 11 AND WK >= 1
    UI->>API: POST /api/series/1/squad {team_id:1, player_ids:[...], submit_type:"final"}
    API->>API: require_role('manager'), verify team ownership & count >= 11
    API->>DB: BEGIN IMMEDIATE
    API->>DB: Check existing status != 'final'
    API->>DB: Upsert SquadSubmission (status='final')
    API->>DB: DELETE FROM SeriesSquadPlayers WHERE series_id=1 AND team_id=1
    loop Insert Selected Players
        API->>DB: INSERT INTO SeriesSquadPlayers (series_id, team_id, player_id)
        Note over DB: Trigger trg_squad_player_in_team verifies team_id<br/>Trigger trg_squad_not_locked verifies lock
    end
    API->>DB: COMMIT
    API-->>UI: HTTP 200 {"status": "final", "message": "Squad finalized"}
    UI->>UI: Close modal, switch button to "View Squad", lock edits
    UI-->>Mgr: Display success toast "Squad locked permanently"
```

---

### FLOW-008: Public / Fan Squad Inspection

- **Identifier:** `FLOW-008` [VERIFIED: `series.html`, `series.js:openViewSquadModal`, `app.py`]
- **Actors:** Authenticated Fan, Manager, Admin, or Unauthenticated Guest.
- **Trigger:** User clicks "View Squad" on any series card where a squad exists.
- **Preconditions:**
  1. If squad status is `draft`, only the owning team manager or admin can view it. Fans and other managers receive empty / 403.
  2. If squad status is `final`, anyone (including guests and fans) can view it.
- **Execution Lifecycle:**
  1. User clicks "View Squad (15 Players)".
  2. Frontend opens modal `#squadViewModal`.
  3. Client executes `GET /api/series/<sid>/squad?team_id=<tid>`.
  4. Server checks authorization:
     - If `status == 'draft'` and `current_user.team_id != tid` and `role != 'admin'`: returns empty/locked response.
     - If `status == 'final'`: returns complete player list with roles and batting/bowling styles.
  5. Frontend renders modal header (Series name, Team name, "Final Locked" badge).
  6. Frontend computes and renders Squad Mix distribution:
     - 4 Role distribution badges with counts and exact brand colors.
     - Balance indicator (remainder calculation).
  7. Frontend renders compact grid of all squad members with player portraits, names, roles, and jersey numbers.
  8. User presses `Escape` or clicks `✕` button -> modal closes cleanly with zero scroll overflow.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Fan as Authenticated Fan / Guest
    participant UI as series.html (#squadViewModal)
    participant API as app.py (/api/series/S/squad)
    participant DB as SQLite (cricket_stats.db)

    Fan->>UI: Clicks "View Squad" on India card
    UI->>API: GET /api/series/1/squad?team_id=3
    API->>DB: SELECT status FROM SquadSubmission WHERE series_id=1 AND team_id=3
    DB-->>API: status = 'final'
    API->>DB: SELECT p.* FROM SeriesSquadPlayers sp JOIN Players p ON sp.player_id=p.id
    DB-->>API: 15 player rows
    API-->>UI: HTTP 200 {status: "final", players: [...]}
    UI->>UI: Render Squad Mix pills (BAT 5, BOWL 5, AR 3, WK 2)
    UI->>UI: Render 15 player cards in zero-scroll dialog
    UI-->>Fan: Displays complete finalized squad
```

---

### FLOW-009: User Profile & Password Update

- **Identifier:** `FLOW-009` [VERIFIED: `profile.html`, `profile.js`, `app.py`]
- **Actors:** Any authenticated user (Fan, Manager, Admin).
- **Trigger:** User navigates to `profile.html` via user menu in Navbar.
- **Preconditions:** Active session token in `localStorage`.
- **Execution Lifecycle:**
  1. **Profile Data Loading:**
     - On page load, client sends `GET /api/auth/profile` with Bearer token.
     - Server returns user profile: `{id, fullname, email, role, team_id, team_name, avatar_url, created_at}`.
     - Form fields are populated with current user data.
  2. **Update Full Name:**
     - User edits Full Name field ("Babar Azam Updated") and clicks "Save Changes".
     - Client submits `PUT /api/auth/profile` `{fullname: "Babar Azam Updated"}`.
     - Server updates `users.fullname`, updates `localStorage.cricketUser`, and displays toast `"Profile updated successfully"`.
  3. **Change Password:**
     - User enters Current Password ("oldpass123"), New Password ("newpass123"), and Confirm New Password ("newpass123").
     - Client checks `newPassword === confirmNewPassword` and `newPassword.length >= 8`.
     - Submits `POST /api/auth/password` `{current_password, new_password}`.
     - Server fetches `password_hash`, verifies `check_password_hash(hash, current_password)`.
     - If valid: generates new hash with PBKDF2 1,000,000 iterations, updates `users.password_hash`, logs audit event `PASSWORD_CHANGE`.
     - Returns HTTP 200 `{"message": "Password updated successfully"}`.
- **Error / Alternate Paths:**
  - *Current password incorrect:* Server returns 400 `{"error": "Current password is incorrect"}`.
  - *New password <8 characters:* Server returns 400 `{"error": "Password must be at least 8 characters long"}`.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor User as Authenticated User
    participant UI as profile.html
    participant API as app.py (/api/auth/password)
    participant DB as SQLite (cricket_stats.db)

    User->>UI: Inputs current password & new password
    UI->>UI: Validate match & length >= 8
    UI->>API: POST /api/auth/password {current_password, new_password}
    API->>DB: SELECT password_hash FROM users WHERE id = current_user.id
    API->>API: werkzeug.check_password_hash(hash, current_password)
    alt Password verification fails
        API-->>UI: HTTP 400 {"error": "Current password is incorrect"}
        UI-->>User: Show red error toast
    else Password matches
        API->>API: werkzeug.generate_password_hash(new_password, pbkdf2:sha256:1000000)
        API->>DB: UPDATE users SET password_hash = ? WHERE id = ?
        API->>DB: INSERT INTO audit_log (action='PASSWORD_CHANGE')
        API-->>UI: HTTP 200 {"message": "Password updated successfully"}
        UI->>UI: Reset password form inputs
        UI-->>User: Show green success toast
    end
```

---

### FLOW-010: User Avatar Upload & Removal

- **Identifier:** `FLOW-010` [VERIFIED: `profile.html`, `media.py`, `app.py`]
- **Actors:** Any authenticated user (Fan, Manager, Admin).
- **Trigger:** User clicks "Upload Photo" or "Remove Photo" on `profile.html`.
- **Preconditions:** Authenticated session.
- **Execution Lifecycle:**
  1. **Upload Avatar:**
     - User selects image file (`avatar.png`).
     - Client verifies file size < 5MB and extension in `['png', 'jpg', 'jpeg', 'webp']`.
     - Submits `POST /api/uploads/avatar` (multipart/form-data with Bearer token).
     - Backend (`media.py`):
       - Verifies image integrity using Pillow.
       - Strips EXIF metadata.
       - Saves file as `images/uploads/avatars/<uuid>.webp`.
       - Updates `users.avatar_url = '/images/uploads/avatars/<uuid>.webp'` for `current_user.id`.
       - Returns `{avatar_url: "/images/uploads/avatars/<uuid>.webp"}`.
     - Frontend updates avatar image on profile page and navbar badge. Updates `localStorage.cricketUser.avatar_url`.
  2. **Remove Avatar:**
     - User clicks "Remove Photo".
     - Submits `DELETE /api/uploads/avatar`.
     - Backend sets `users.avatar_url = NULL` for current user.
     - (Optional: deletes uploaded file from disk if under `images/uploads/avatars/`).
     - Frontend resets avatar display to default generic avatar placeholder SVG.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor User as Authenticated User
    participant UI as profile.html
    participant Media as media.py (/api/uploads/avatar)
    participant DB as SQLite (cricket_stats.db)

    User->>UI: Selects avatar image file
    UI->>Media: POST /api/uploads/avatar (multipart/form-data)
    Media->>Media: Pillow validation & strip EXIF
    Media->>Media: Save file to images/uploads/avatars/{uuid}.webp
    Media->>DB: UPDATE users SET avatar_url = ? WHERE id = ?
    Media-->>UI: HTTP 200 {"avatar_url": "/images/uploads/avatars/{uuid}.webp"}
    UI->>UI: Update avatar preview and Navbar badge
    UI->>UI: Update localStorage.cricketUser
    UI-->>User: Show toast "Avatar uploaded successfully"
```

---

### FLOW-011: Manager Revocation, Reinstatement & Removal

- **Identifier:** `FLOW-011` [VERIFIED: `admin.html`, `admin.js`, `app.py`]
- **Actors:** System Administrator (`role='admin'`).
- **Trigger:** Admin clicks "Revoke Invitation" or "Delete Manager" on Managers tab in `admin.html`.
- **Preconditions:** Authenticated as Admin.
- **Execution Lifecycle:**
  1. **Revoke Pending Invitation:**
     - Admin views pending invitation for Team "England".
     - Clicks "Revoke".
     - Submits `POST /api/admin/invitations/<id>/revoke`.
     - Backend executes:
       ```sql
       UPDATE invitations
       SET status = 'revoked'
       WHERE id = ? AND status = 'pending'
       ```
     - Invitation token becomes immediately invalid. Any manager attempting to accept receives HTTP 400.
  2. **Delete / Dismiss Active Manager:**
     - Admin views active manager row (User ID 2, "Pat Cummins", Team Australia).
     - Clicks "Remove Manager". Confirms browser modal.
     - Submits `DELETE /api/admin/managers/<user_id>`.
     - Backend processing:
       - Deletes active sessions for user: `DELETE FROM sessions WHERE user_id = ?`.
       - Deletes user account: `DELETE FROM users WHERE id = ? AND role = 'manager'`.
       - Logs audit event `DELETE_MANAGER`.
     - Team Australia is now vacant and eligible for a new invitation.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Admin as System Administrator
    participant UI as admin.html (Managers Tab)
    participant API as app.py (/api/admin/...)
    participant DB as SQLite (cricket_stats.db)

    Admin->>UI: Clicks "Remove Manager" on active manager
    UI->>Admin: Confirms deletion action
    Admin->>UI: Confirms dialog
    UI->>API: DELETE /api/admin/managers/2 (Bearer AdminToken)
    API->>API: require_role('admin')
    API->>DB: BEGIN IMMEDIATE
    API->>DB: DELETE FROM sessions WHERE user_id = 2
    API->>DB: DELETE FROM users WHERE id = 2 AND role = 'manager'
    API->>DB: INSERT INTO audit_log (action='DELETE_MANAGER')
    API->>DB: COMMIT
    API-->>UI: HTTP 200 {"message": "Manager removed successfully"}
    UI->>UI: Re-fetch manager list; show vacant slot for team
    UI-->>Admin: Show success toast
```

---

### FLOW-012: Public Contact Message Submission

- **Identifier:** `FLOW-012` [VERIFIED: `landing.html`, `index.html`, `app.py:contact_post`]
- **Actors:** Unauthenticated Guest or Authenticated User.
- **Trigger:** User fills out the Contact Us form in footer or contact section.
- **Preconditions:** Server and database online.
- **Execution Lifecycle:**
  1. User fills Name ("Wasim Akram"), Email ("wasim@cricket.pk"), and Message ("Inquiry regarding tournament scheduling").
  2. Clicks "Send Message".
  3. Client validates non-empty inputs and email format.
  4. Submits `POST /api/contact` `{name, email, message}`.
  5. Backend checks rate limit (`Limiter`).
  6. Backend inserts message:
     ```sql
     INSERT INTO contact_messages (name, email, message, created_at)
     VALUES (?, ?, ?, CURRENT_TIMESTAMP)
     ```
  7. Backend returns HTTP 201 Created: `{"message": "Thank you for contacting us. Your message has been received."}`.
  8. Client displays green success alert and clears form fields.
  9. Note: No email is transmitted via SMTP; messages reside purely in the `contact_messages` database table (see GAP-004 / Part 19).
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor Guest as Any Visitor / Fan
    participant UI as landing.html / index.html
    participant API as app.py (/api/contact)
    participant DB as SQLite (cricket_stats.db)

    Guest->>UI: Fills Name, Email & Message
    Guest->>UI: Clicks "Send Message"
    UI->>API: POST /api/contact {name, email, message}
    API->>API: Validate fields & apply rate limit
    API->>DB: INSERT INTO contact_messages (name, email, message)
    API-->>UI: HTTP 201 {"message": "Thank you for contacting us..."}
    UI->>UI: Clear form inputs & display success alert
    UI-->>Guest: Shows "Message received successfully"
```

---

### FLOW-013: User Session Logout

- **Identifier:** `FLOW-013` [VERIFIED: `navbar.js`, `app.py:logout`, `rbac.py:revoke_session`]
- **Actors:** Any authenticated user.
- **Trigger:** User clicks "Sign Out" / "Logout" link in the global navbar or mobile drawer.
- **Preconditions:** Active session in browser `localStorage`.
- **Execution Lifecycle:**
  1. User clicks "Sign Out".
  2. Client retrieves `cricketToken` from `localStorage`.
  3. Client executes `POST /api/logout` with `Authorization: Bearer <token>`.
  4. Backend hashes incoming token with SHA-256 and deletes session row:
     ```sql
     DELETE FROM sessions WHERE token_hash = ?
     ```
  5. Backend logs `LOGOUT` in `audit_log`.
  6. Backend returns HTTP 200 `{"message": "Logged out successfully"}`.
  7. Client clears `localStorage.removeItem('cricketToken')` and `localStorage.removeItem('cricketUser')`.
  8. Client redirects browser to `login.html`.
- **Alternate / Offline Path:**
  - Even if server call fails or network is disconnected, client forcibly executes `localStorage.clear()` and redirects to `login.html` ensuring no orphaned credential remains in browser storage.
- **Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    actor User as Authenticated User
    participant UI as Global Navbar (navbar.js)
    participant API as app.py (/api/logout)
    participant DB as SQLite (cricket_stats.db)

    User->>UI: Clicks "Sign Out"
    UI->>API: POST /api/logout (Authorization: Bearer Token)
    API->>DB: DELETE FROM sessions WHERE token_hash = SHA256(Token)
    API->>DB: INSERT INTO audit_log (action='LOGOUT')
    API-->>UI: HTTP 200 {"message": "Logged out successfully"}
    UI->>UI: localStorage.removeItem('cricketToken')
    UI->>UI: localStorage.removeItem('cricketUser')
    UI->>UI: window.location.href = 'login.html'
    UI-->>User: Redirects to Login Screen
```
"""

with open('dossier_work/part_13.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_13.md successfully, length:", len(content))
