# Part 3: Section 6 (Q50-Q55), Section 7 (Q56-Q68)
import os

out_path = os.path.join('srs_analysis', 'ANSWERS.md')

part3_content = """
## SECTION 6: Admin features

### Q50
**Answer:** 
- **Complete Control Directory on `admin.html`:**
  - **Tabs:**
    - Tab Button: ID `tab-btn-managers`, Label `"Manager Accounts & Invitations"`, triggers tab switch to `#panel-managers`.
    - Tab Button: ID `tab-btn-branding`, Label `"Platform Branding"`, triggers tab switch to `#panel-branding`.
  - **Panel 1 (`#panel-managers`):**
    - Summary Strip: `#statCoveredCount` (covered teams count), `#statCoveredMeter` (progress bar fill), `#statPendingCount` (pending invites count), `#statFreeCount` (unassigned teams count).
    - Form `#inviteForm` (triggers `POST /api/admin/managers/invite` via `submitInvite()`):
      - Select `#invite-team-select` (unassigned teams dropdown).
      - Input `#invite-email-input` (type `email`, manager target email).
      - Button `#btnInviteSubmit` (type `submit`, label `"Send Manager Invitation"`).
    - Result Box `#inviteResultBox`:
      - Code box `#inviteUrlCode` (displays `/register-manager.html?token=...`).
      - Button `#copyInviteBtn` (label `"Copy Link"`, copies URL to clipboard).
    - Managers Table Container `#mgrWrap`:
      - Renders rows from `GET /api/admin/managers` with action buttons:
        - `"Revoke"`: calls `POST /api/admin/managers/<id>/revoke`.
        - `"Reinstate"`: calls `POST /api/admin/managers/<id>/reinstate`.
        - `"Delete"`: calls `DELETE /api/admin/managers/<id>`.
        - Active invitations table renders `"Revoke"` calling `DELETE /api/admin/invitations/<id>`.
  - **Panel 2 (`#panel-branding`):**
    - Form/Inputs:
      - Input `#siteNameInput` (text, site name, max 40 chars; counter `#siteNameCount`).
      - Dropzone `#logoDrop` / File Input `#logoFileInput` (file picker for branding logo; calls `POST /api/admin/settings/logo`).
      - Button `#btnSaveBranding` (label `"Save Branding"`; calls `PUT /api/admin/settings`).
      - Button `#btnDiscardBranding` (label `"Discard"`).
      - Button `#btnResetBranding` (label `"Reset to Default"`).
      - Live Preview Elements: `#pvNavMark`, `#pvNavName`, `#pvDocMark`, `#pvDocName`.
- **Are Team/Player editors and Series management separate pages or sections of `admin.html`?**
  **They are completely separate pages.**
  - Teams management is hosted on `teams.html`.
  - Players management is hosted on `players.html`.
  - Series management is hosted on `series.html`.
  `admin.html` focuses exclusively on Manager account invitations/moderation and platform branding.
**Evidence:** `admin.html:1-350`, `admin.html` inline script lines 351-780.
**Status:** VERIFIED
**Notes:** None.

---

### Q51
**Answer:** 
1. **Audit-log viewer:** **NO.** Does not exist in `admin.html` or anywhere in the UI. Table `audit_log` exists in SQLite, but no endpoint or UI table exposes it.
2. **User table:** **PARTIALLY.** `admin.html` contains a table for **Manager accounts only** (`#mgrWrap`). There is no table or UI to view, filter, or moderate **Fan** accounts.
3. **Statistics overview:** **PARTIALLY.** `admin.html` displays three manager coverage metric cards (`#statCoveredCount`, `#statPendingCount`, `#statFreeCount`). Total teams, total players, and total system users metric cards **do not exist on `admin.html`** (they exist only on `index.html` for logged-in users).
4. **Contact-messages viewer:** **NO.** Does not exist. Table `contact_messages` receives submissions, but neither an API endpoint nor an administrative UI view exists to read them.
**Evidence:** Code inspection of `admin.html`, `app.py`, and `cricket_stats.db`.
**Status:** VERIFIED
**Notes:** None.

---

### Q52
**Answer:** 
- **Hard delete or Archive:**
  Both team and player deletions are **HARD DELETES** (`DELETE FROM Team WHERE teamName = ?` in `app.py:598`, and `DELETE FROM Players WHERE playerID = ?` in `app.py:838`). There is no `is_deleted`, `archived`, or soft-delete column in either table.
- **Safety check / Confirmation Dialog:**
  Both deletions enforce custom modal confirmation dialogs in the UI:
  - **Team Deletion (`teams.js:470-490`, `teams.html`):**
    - Modal: `#deleteTeamModal`
    - Exact Text: `"Delete \\"{team.teamName}\\"? This cannot be undone."`
    - Action Button: ID `#delete-team-confirm`, Label `"Delete Team"`
  - **Player Deletion (`players.js:985-1010`, `players.html`):**
    - Modal: `#deleteModal`
    - Exact Text: `"Delete \\"{p.playerName}\\"? This cannot be undone."`
    - Action Button: ID `#delete-confirm`, Label `"Delete Player"`
  - **Backend Safety Locks:**
    - A team cannot be deleted if it has enrolled series or active players without cascading.
    - A player cannot be deleted if locked in a finalized tournament squad (`app.py:828-834`: `'Player is locked in a finalized squad'`, HTTP 409).
**Evidence:** `teams.js:470-495`, `players.js:985-1015`, `app.py:598-618, 821-842`.
**Status:** VERIFIED
**Notes:** None.

---

### Q53
**Answer:** 
- **Image Inputs (File Upload vs Path Text):**
  - **Player Portraits:** **BOTH.** Modal `#playerModal` in `players.html` provides both a file upload input (`<input type="file" id="player-portrait-file">`) and a text URL input (`<input type="text" id="playerPic">`). Uploading a file invokes `POST /api/players/<pid>/portrait` which auto-populates the text input with the returned path.
  - **Team Flags:** **BOTH.** Modal `#teamModal` in `teams.html` provides a file upload input (`<input type="file" id="team-flag-file">`) calling `POST /api/teams/<name>/flag` as well as a text URL input.
  - **User Avatars:** **File Upload.** Modal in `profile.html` provides dropzone `#avatar-dropzone` / file input `#avatar-file-input` calling `POST /api/me/avatar`.
  - **Platform Branding Logo:** **File Upload.** Dropzone `#logoDrop` / `#logoFileInput` calling `POST /api/admin/settings/logo`.
- **Storage Location and Naming:**
  - Handled by `process_and_save_image()` in `media.py`:
    - Storage directories:
      - Avatars: `images/uploads/avatars/`
      - Players: `images/uploads/players/`
      - Flags: `images/uploads/flags/`
      - Branding: `images/uploads/branding/`
    - Naming convention: Cryptographic 32-hex character UUIDv4 plus extension:
      `filename = f"{uuid.uuid4().hex}{out_ext}"` (e.g., `4f9a1c8e3b2d4f5a6b7c8d9e0f1a2b3c.jpg`).
    - Processing: Pillow strips EXIF metadata, resizes within kind-specific bounding boxes (`avatar`: 512x512, `player`: 600x800, `flag`: 400x300, `branding`: 512x512), converts RGBA to PNG or RGB to JPEG (quality 88), and enforces a 3 MB file size ceiling.
**Evidence:** `media.py:1-90`, `app.py:221-245, 285-305, 622-645, 844-865`.
**Status:** VERIFIED
**Notes:** None.

---

### Q54
**Answer:** 
- **Inputs & Validation for Series Creation (`POST /api/series`):**
  - `seriesName`: String, required, max length 120 characters (`str_field(data, 'seriesName', max_len=120)`).
  - `seriesType`: String, optional, max length 50 characters, defaults to `'Tournament'` if omitted.
  - `teams`: Array of team name strings.
- **Minimum Number of Teams:**
  - Exactly **2 distinct teams**. If `teams` is not a list or contains fewer than 2 teams:
    Error: `'A series requires at least 2 distinct participating teams'` (HTTP 400).
- **Uniqueness & Existence Checks:**
  - Case-insensitive duplicate check in team list: if duplicate team submitted:
    Error: `'Duplicate team "{t_str}" in series team list'` (HTTP 400).
  - Registry existence check: validates each team against `Team` table:
    Error: `'Team "{t_name}" does not exist in registry'` (HTTP 404).
- **Side Effects Created:**
  1. Inserts master row in `Series (seriesName, seriesType, teamsCount)`.
  2. Inserts `SeriesTeams (seriesID, teamName)` for each participating team.
  3. Inserts `SquadSubmission (seriesID, teamName, status)` initialized to `'pending'` for each team.
  4. Records `audit_log` row: action `'SERIES_CREATE'`, detail `'Created series <seriesName>'`.
  5. Records `change_log` row: entity `'series'`, entityKey `<seriesID>`, action `'created'`.
  6. **Notifications:** **NONE.** No notifications are generated.
**Evidence:** `app.py:1030-1077`.
**Status:** VERIFIED
**Notes:** None.

---

### Q55
**Answer:** 
- **Invitation Creation Inputs:**
  - `teamName`: String, required (`str_field(data, 'teamName')`).
  - `email`: Email string, required (`email_field(data)`).
- **Validation Rules & Exact Conflict Messages:**
  - Team does not exist: `'Team not found'` (HTTP 404).
  - Team already has active manager: `'Team "{team_name}" already has an active manager'` (HTTP 409).
  - Team already has open invitation: `'Team "{team_name}" already has an open invitation'` (HTTP 409).
  - Email already registered: `'That email already belongs to an existing account'` (HTTP 409).
- **Link & Token Format Returned:**
  - Returns HTTP 201 with JSON:
    ```json
    {
      "email": "manager@pcb.com.pk",
      "inviteLink": "/register-manager.html?token=43_character_urlsafe_token",
      "success": true,
      "teamName": "Pakistan Cricket Team",
      "token": "43_character_urlsafe_token"
    }
    ```
- **Can admin list and revoke invitations in UI?**
  **YES.** `admin.html` displays an active invitations table in `#panel-managers`. Each row renders team name, invited email, expiration date, and a `"Revoke"` button that triggers `DELETE /api/admin/invitations/<id>`.
**Evidence:** `app.py:323-373, 375-398`, `admin.html:120-195`.
**Status:** VERIFIED
**Notes:** None.

---

## SECTION 7: Pages, elements and states (for the wireframes)

### Q56
**Answer:** 
- **`landing.html` vs `index.html` Purpose:**
  - `landing.html` is the **public unauthenticated landing page** for guests and marketing visitors.
  - `index.html` is the **authenticated app dashboard** for logged-in users (Fans, Managers, Admins). If an unauthenticated guest attempts to visit `index.html`, `shell.js:43` intercepts the load and redirects them to `landing.html`.
- **`landing.html` Specification:**
  - **File & Route:** `landing.html` (served at `/`, `/landing`, `/landing.html`).
  - **Who can open:** Public (Guest, Fan, Manager, Admin).
  - **Arrival / Next Destinations:** Entry point for new users; links to `login.html`, `signup.html`, and anchor sections (`#about`, `#inside`, `#how`).
  - **Visual Layout:**
    1. Capsule Navigation Header (`#app-header`, public variant).
    2. Hero Section: Headline `"The Definitive Registry for World Cricket"`, subhead, primary CTA `"Explore Teams"` / `"Create Account"`, secondary CTA `"Login"`.
    3. Live Stat Pill Counter (teams, players, tournaments).
    4. Feature Highlights Grid (`#inside`): Teams Directory, Player Profiles, Tournament Squads, Live Changes.
    5. How It Works Steps (`#how`): 3-step walkthrough (Discover -> Build -> Compete).
    6. Footer with branding and Contact Modal trigger button.
  - **Element Directory:**
    - `#app-header`: Public navigation capsule (`navbar.js`).
    - `#hero-explore-btn`: Primary CTA anchor to `#inside`.
    - `#hero-register-btn`: Register anchor to `signup.html`.
    - `#contact-open-btn`: Button triggering `#contact-modal`.
    - `#contact-modal`: Modal form (`#contact-name`, `#contact-email`, `#contact-message`, `#contact-submit-btn`) calling `POST /api/contact`.
  - **States:**
    - Loading: Instant static render.
    - Error: Inline notification in contact modal on network failure (`"Could not send message. Please try again."`).
**Evidence:** `landing.html:1-320`, `shell.js:43`, `navbar.js:70-135`.
**Status:** VERIFIED
**Notes:** None.

---

### Q57
**Answer:** 
- **`login.html` Specification:**
  - **File & Route:** `login.html` (served at `/login`, `/login.html`).
  - **Who can open:** Public.
  - **Arrival / Next:** Arrives from landing CTA or header; redirects on success to `index.html`.
  - **Visual Layout:**
    Centered card layout on dark gradient backdrop:
    1. Logo & Brand Title (`"CricketStats Pro"`).
    2. Header: `"Welcome back"`, subhead `"Sign in to manage teams, squads and stats"`.
    3. Global Error Alert Box (`#form-error`).
    4. Form `#loginForm`:
       - Email Input Field with label, icon, and validation container.
       - Password Input Field with label, toggle visibility button (`#toggle-password`), and validation container.
       - Utility Row: `"Remember me"` checkbox (`#remember`) and `"Forgot password?"` button (`#forgot-btn`).
       - Submit Button (`#login-btn`).
    5. Footer Link: `"Don't have an account? Register Now"` -> `signup.html`.
  - **Element Directory:**
    - Form: ID `loginForm`, calls `POST /api/login`.
    - Email: ID `email`, type `email`, required, placeholder `"you@example.com"`.
    - Password: ID `password`, type `password`, required, placeholder `""`.
    - Password Toggle: ID `toggle-password`, button toggles `type="text"` / `type="password"`.
    - Remember Me: ID `remember`, type `checkbox`. Saves email to `localStorage.cricketRememberEmail`.
    - Forgot Password: ID `forgot-btn`, displays info message: `"Password reset is not available yet. Ask an administrator to reset it for you."`.
    - Submit: ID `login-btn`, class `.cr-btn-p`, busy text `"Logging in..."`.
  - **States:**
    - Busy: Button disabled, label changes to `"Logging in..."`.
    - Error (401): `#form-error` displays `"Incorrect email or password."`.
    - Error (429): Displays `"Too many failed login attempts. Please wait a minute."`.
**Evidence:** `login.html:1-120`, `login.js:1-135`.
**Status:** VERIFIED
**Notes:** None.

---

### Q58
**Answer:** 
- **`signup.html` Specification:**
  - **File & Route:** `signup.html` (served at `/signup`, `/signup.html`).
  - **Who can open:** Public.
  - **Arrival / Next:** Arrives from landing or login; redirects on success to `login.html`.
  - **Visual Layout:**
    Centered registration card:
    1. Brand header with icon and title `"Create your Fan Account"`.
    2. Global Error Box (`#form-error`).
    3. Form `#signupForm`:
       - Full Name Field (`#fullname`).
       - Email Field (`#email`).
       - Password Field (`#password`).
       - Confirm Password Field (`#confirm`).
       - Submit Button (`#signup-btn`).
    4. Footer Link: `"Already have an account? Sign in"` -> `login.html`.
  - **Element Directory:**
    - Form: ID `signupForm`, calls `POST /api/register`.
    - Full Name: ID `fullname`, type `text`, required, placeholder `"Your Name"`.
    - Email: ID `email`, type `email`, required, placeholder `"you@example.com"`.
    - Password: ID `password`, type `password`, required, placeholder `"At least 6 characters"`.
    - Confirm Password: ID `confirm`, type `password`, required, placeholder `"Re-enter your password"`.
    - Submit: ID `signup-btn`, label `"Create Account"`, busy text `"Creating account..."`.
  - **States:**
    - Password Mismatch: Inline error `"Passwords do not match."`.
    - Duplicate Email (409): `#form-error` displays `"An account with this email already exists."`.
    - Short Password: If < 8 chars, backend rejects with `"Password must be 8 to 128 characters"`.
**Evidence:** `signup.html:1-110`, `auth.js:60-82`.
**Status:** VERIFIED
**Notes:** None.

---

### Q59
**Answer:** 
- **`register-manager.html` Specification:**
  - **File & Route:** `register-manager.html` (served at `/register-manager`, `/register-manager.html`).
  - **Who can open:** Invited Team Managers holding a valid token in the query string (`?token=...`).
  - **Arrival / Next:** Arrives from administrative invitation link; on successful registration, logs in automatically and redirects to `index.html`.
  - **Visual Layout:**
    Card layout with two primary operational views:
    1. **Verification View (`#token-verify-box`):** Spinner showing `"Verifying invitation token..."`.
    2. **Invalid/Expired View (`#token-invalid-box`):** Warning header `"Invitation Invalid or Expired"` with specific failure explanation and button to return to home.
    3. **Registration Form View (`#registration-box`):**
       - Read-only team banner and badge.
       - Input `#assigned-team` (disabled).
       - Input `#invited-email` (disabled).
       - Input `#fullname` (editable).
       - Input `#password` (editable).
       - Input `#confirm-password` (editable).
       - Button `#submit-btn` (`"Complete Manager Registration"`).
  - **Element Directory:**
    - Token URL parameter: read via `new URLSearchParams(window.location.search).get('token')`.
    - Token validation: calls `GET /api/invitations/<token>` on DOMContentLoaded.
    - Submit Handler: calls `POST /api/register/manager` with `{ token, fullname, password }`.
  - **States:**
    - Invalid Token (404): Displays `"Invalid invitation token"`.
    - Expired/Used (410): Displays `"This invitation has expired"` or `"This invitation has already been used"`.
    - Password Mismatch: Inline alert `"Passwords do not match"`.
**Evidence:** `register-manager.html:1-210`, `app.py:459-525`.
**Status:** VERIFIED
**Notes:** None.

---

### Q60
**Answer:** 
- **`teams.html` Specification:**
  - **File & Route:** `teams.html` (served at `/teams`, `/teams.html`).
  - **Who can open:** Fan, Manager, Admin (Guest redirected if accessing authenticated app features).
  - **Visual Layout:**
    1. Navigation capsule (`#app-header`, app variant).
    2. Hero banner: Page Title `"International Teams"`, subtitle, and Admin Action Button (`#add-team-btn`, visible only to Admin).
    3. Filter & Search Toolbar:
       - Search Input (`#team-search`).
       - Team Type Filter Pills (`"All"`, `"Men"`, `"Women"`).
    4. Teams Grid (`#teams-grid`): Responsive card grid rendering team flag, country, head coach, captain, player count, and view roster button.
    5. Modal `#teamModal`: Form for adding/editing team (`#teamName`, `#country`, `#coach`, `#captain`, `#team-flag-file`).
    6. Modal `#deleteTeamModal`: Deletion confirmation dialog (`#delete-team-text`, `#delete-team-confirm`).
  - **Element Directory:**
    - Search: ID `team-search`, input event triggers client-side filter across `teamsList`.
    - Add Team: ID `add-team-btn`, opens `#teamModal`.
    - Teams Grid: ID `teams-grid`.
    - Roster Link: Each card contains `<a href="roster.html?team=...">View Squad</a>`.
  - **States:**
    - Loading: Grid displays animated placeholder skeleton cards.
    - Empty: Displays `"No teams found matching your filter criteria."`.
    - Error: Displays toast notification `"Failed to load teams."`.
**Evidence:** `teams.html:1-180`, `teams.js:1-550`.
**Status:** VERIFIED
**Notes:** None.

---

### Q61
**Answer:** 
- **`roster.html` Specification:**
  - **File & Route:** `roster.html` (served at `/roster`, `/roster.html?team=<team_name>`).
  - **Who can open:** Fan, Manager, Admin.
  - **Visual Layout:**
    1. Header navigation capsule (`#app-header`).
    2. Team Hero Banner: Team Flag, Team Name (`#team-name`), Coach, Captain, Manager Name, Total Players Count.
    3. Toolbar:
       - Search Input (`#roster-search`).
       - Role Filter Pills: `"All"`, `"Batsmen"`, `"Bowlers"`, `"All-Rounders"`, `"Wicket-Keepers"`.
       - Add Player Button (visible if Admin or Manager of this team).
    4. Roster Table (`#roster-table`): Unified data table rendering Photo, Player Name, Role, Batting Style, Bowling Style, Batting Order, and Actions (Edit/Delete).
  - **Element Directory:**
    - Team Param: Parsed from URL query parameter `team`.
    - Table Body: ID `roster-tbody`.
    - Role Pills: Container `#role-filters`.
  - **States:**
    - Loading: Table renders skeleton rows.
    - Empty: Displays `"No players found for this team."`.
    - Error: Toast `"Failed to load team roster."`.
**Evidence:** `roster.html:1-160`, `roster.js:1-450`.
**Status:** VERIFIED
**Notes:** None.

---

### Q62
**Answer:** 
- **`players.html` Specification:**
  - **File & Route:** `players.html` (served at `/players`, `/players.html`).
  - **Who can open:** Fan, Manager, Admin.
  - **Visual Layout:**
    1. Navigation capsule (`#app-header`).
    2. Header: Title `"Player Registry"`, count subtitle, and `"Add Player"` button (`#add-player-btn`, Admin & Manager).
    3. Filter Bar:
       - Search Input (`#player-search`).
       - Team Dropdown Filter (`#filter-team`).
       - Role Pills (`"All"`, `"Batsman"`, `"Bowler"`, `"All-Rounder"`, `"Wicket-Keeper"`).
    4. Players Card Grid (`#players-grid`): Photo, Name, Country Flag, Team, Role Badge, View Profile button.
    5. Player Profile Modal (`#playerCardModal`):
       - Header: Large Portrait, Player Name, Nationality/Flag, Team Name, Role Badge.
       - Statistics & Spec Grid:
         - **Batting Position / Order:** Displayed from `battingPosition` / `battingOrder` (e.g. `"Top Order (1-3)"`).
         - **Batting Style:** (e.g. `"Right-hand bat"`).
         - **Bowling Style:** (e.g. `"Right-arm fast-medium"`).
         - **Matches / Profile Data:** Rendered from player profile record.
       - Close Button.
    6. Admin/Manager Player Editor Modal (`#playerModal`): Form fields `#playerName`, `#playerRole`, `#teamName`, `#battingStyle`, `#bowlingStyle`, `#battingPosition`, `#player-portrait-file`.
    7. Delete Player Modal (`#deleteModal`).
  - **Element Directory:**
    - Search: ID `player-search`.
    - Grid: ID `players-grid`.
    - Modal: ID `playerCardModal`.
  - **States:**
    - Loading: Grid renders shimmer cards.
    - Empty: Displays `"No players match your search and filter criteria."`.
    - Error: Toast `"Unable to load players registry."`.
**Evidence:** `players.html:1-260`, `players.js:1-1050`.
**Status:** VERIFIED
**Notes:** The public profile view modal is named `#playerCardModal`, while the CRUD editing modal is named `#playerModal`.

---

### Q63
**Answer:** 
- **`series.html` Specification:**
  - **File & Route:** `series.html` (served at `/series`, `/series.html`).
  - **Who can open:** Fan, Manager, Admin.
  - **Visual Layout:**
    1. Navigation capsule (`#app-header`).
    2. Series Header: Title `"Tournaments & Series"`, Create Series button (`#create-series-btn`, Admin only).
    3. Series Cards Grid (`#series-list`): Renders Series Name, Series Type badge, participating teams flags and names, and per-team Squad action buttons:
       - `"View Squad"`: Opens `#squadViewModal`.
       - `"Select Squad"`: Visible only to Manager for their enrolled team; opens `#squadSelectModal`.
    4. Admin Create Series Modal (`#createSeriesModal`): Form inputs `#seriesName`, `#seriesType`, and multi-select team checkboxes.
    5. **Squad Selection Modal (`#squadSelectModal`):**
       - Split view container:
         - **Left Control Pane:** Series info, team badge, progress bar (11 minimum, 25 maximum), role counts (`#ss-cnt-wk`, `#ss-cnt-bat`, `#ss-cnt-ar`, `#ss-cnt-bowl`), summary status text (`#ss-footer-summary`), button `"Save Draft"` (`#btn-save-draft`), button `"Submit & Lock Squad"` (`#btn-submit-squad`).
         - **Right Selection Pane:** Roster filter tabs and selectable player cards with checkmark toggles.
    6. **Squad View Modal (`#squadViewModal`):**
       - Split-pane layout:
         - **Left Metrics Pane:** Series title, Team flag and name, Status Badge (`#sv-stat-badge`), Total Players Metric (`#sv-stat-total`), Segmented Distribution Meter (`#sv-seg-wk`, `#sv-seg-bat`, `#sv-seg-ar`, `#sv-seg-bowl`), Role Breakdown Cards (`#sv-roles`).
         - **Right Cards Grid Pane:** `#sv-cards` rendering full player detail cards with portraits, or private draft empty state notice.
  - **States:**
    - Private Draft (Fan/Rival): Displays empty grid with `"Squad is private while in draft state."`.
    - Loading: Displays spinner in modal container.
**Evidence:** `series.html:1-350`, `series.js:1-6300`.
**Status:** VERIFIED
**Notes:** None.

---

### Q64
**Answer:** 
- **`admin.html` Specification:**
  - **File & Route:** `admin.html` (served at `/admin`, `/admin.html`).
  - **Who can open:** Admin only. Unauthenticated users redirected to `landing.html`; Fans/Managers receive HTTP 403.
  - **Visual Layout:**
    1. Header navigation capsule (`#app-header`).
    2. Admin Title Header: `"Platform Administration"`.
    3. Tab Navigation Bar:
       - Tab 1: `"Manager Accounts & Invitations"` (`#tab-btn-managers`).
       - Tab 2: `"Platform Branding"` (`#tab-btn-branding`).
    4. Panel 1 (`#panel-managers`):
       - Summary Metrics Bar: Covered Teams (`#statCoveredCount`), Progress Track (`#statCoveredMeter`), Pending Invites (`#statPendingCount`), Unassigned Teams (`#statFreeCount`).
       - Invitation Form (`#inviteForm`): Team dropdown (`#invite-team-select`), Email input (`#invite-email-input`), Submit button (`#btnInviteSubmit`).
       - Generated Invite Link Box (`#inviteResultBox`, `#inviteUrlCode`, `#copyInviteBtn`).
       - Active Managers Table (`#mgrWrap`): Manager Name, Email, Assigned Team, Status, Actions (`Revoke`, `Reinstate`, `Delete`).
       - Pending Invitations Table: Team, Invited Email, Expiry Date, Action (`Revoke`).
    5. Panel 2 (`#panel-branding`):
       - Site Name Input (`#siteNameInput`, char counter `#siteNameCount`).
       - Logo Upload Dropzone (`#logoDrop`, `#logoFileInput`).
       - Live Navigation & Document Preview (`#pvNavMark`, `#pvNavName`, `#pvDocName`).
       - Action Buttons: Save (`#btnSaveBranding`), Discard (`#btnDiscardBranding`), Reset Default (`#btnResetBranding`).
  - **States:**
    - Unauthorized: Non-admin redirected immediately.
    - Dirty Form: `#dirtyIndicator` displays warning when branding changes are unsaved.
**Evidence:** `admin.html:1-350`, inline script lines 351-780.
**Status:** VERIFIED
**Notes:** None.

---

### Q65
**Answer:** 
- **`profile.html` Specification:**
  - **File & Route:** `profile.html` (served at `/profile`, `/profile.html`).
  - **Who can open:** Fan, Manager, Admin.
  - **Visual Layout:**
    1. Navigation capsule (`#app-header`).
    2. Profile Container:
       - Header: User avatar preview, Full Name, Role badge.
       - Avatar Upload Section: Dropzone `#avatar-dropzone`, File input `#avatar-file-input`, Remove Avatar button `#btn-remove-avatar`.
       - Personal Info Form (`#profile-form`):
         - Input `#fullname` (editable).
         - Input `#email` (read-only/disabled).
         - Input `#role` (read-only/disabled).
         - Input `#teamName` (read-only/disabled, visible for Manager).
         - Button `#btn-save-profile` (`"Save Changes"`).
       - Password Change Form (`#password-form`):
         - Input `#current-password`.
         - Input `#new-password`.
         - Input `#confirm-password`.
         - Button `#btn-change-password` (`"Update Password"`).
  - **Element Directory:**
    - Profile Save: calls `PUT /api/me`.
    - Password Change: calls `PUT /api/me/password`.
    - Avatar Upload: calls `POST /api/me/avatar`.
  - **States:**
    - Success: Toast `"Profile updated successfully."`.
    - Password Mismatch: Toast `"New passwords do not match."`.
**Evidence:** `profile.html:1-180`, `profile.js` / inline script.
**Status:** VERIFIED
**Notes:** None.

---

### Q66
**Answer:** 
- **Navigation Bar Items & Targets (`navbar.js`):**
  - **Guest (`data-variant="public"`):**
    - Links: `Home` (`#top`), `About` (`#about`), `What's Inside` (`#inside`), `How It Works` (`#how`).
    - Actions: `Login` (`login.html`), `Register Now` (`signup.html`).
  - **Fan (`data-variant="app"`):**
    - Links: `Dashboard` (`index.html`), `Players` (`players.html`), `Teams` (`teams.html`), `Series` (`series.html`).
    - Actions: User Chip (`profile.html`, showing initials/avatar, Name, `"Fan"` badge), `Sign Out` button (`#sign-out-btn`).
  - **Manager (`data-variant="app"`):**
    - Links: `Dashboard` (`index.html`), `Players` (`players.html`), `Teams` (`teams.html`), `Series` (`series.html`).
    - Role Button: `My Team` (`roster.html?team=<teamName>`).
    - Actions: User Chip (`profile.html`, showing Name, `"Manager"` badge), `Sign Out` button (`#sign-out-btn`).
  - **Admin (`data-variant="app"`):**
    - Links: `Dashboard` (`index.html`), `Players` (`players.html`), `Teams` (`teams.html`), `Series` (`series.html`).
    - Role Button: `Console` (`admin.html`).
    - Actions: User Chip (`profile.html`, showing Name, `"Admin"` badge), `Sign Out` button (`#sign-out-btn`).
- **Mobile Drawer Behavior:**
  - Implemented via semantic HTML `<details class="cr-menu" id="cr-menu">` with hamburger summary button `<summary class="cr-menu-btn">`.
  - Responsive Breakpoint: Rendered when viewport width is below 880px (`@media (max-width: 880px)`).
  - Contains all navigation links, role-specific buttons (`Admin Console`, `My Team`), user profile shortcut, and a mobile sign-out button (`#sign-out-mob`).
  - Auto-closes on `Escape` key press, clicking outside the panel, or clicking any navigation link.
**Evidence:** `navbar.js:70-246`, `app.css`.
**Status:** VERIFIED
**Notes:** None.

---

### Q67
**Answer:** 
Other pages, modals, drawers, and popups in the project:
1. **Contact Message Modal (`#contact-modal` in `landing.html`):** Pop-up modal containing contact form (`#contact-name`, `#contact-email`, `#contact-message`) submitting to `POST /api/contact`.
2. **Flash Notification / Toast System (`#flash-container` in `shell.js:25-39`):** Dynamic floating toast alert injected into document root, supporting `.flash` and `.flash-error` with auto-dismiss after 3,500ms.
3. **Team Delete Modal (`#deleteTeamModal` in `teams.html`):** Custom modal confirmation dialog for deleting teams.
4. **Player Delete Modal (`#deleteModal` in `players.html`):** Custom modal confirmation dialog for deleting players.
5. **Series Delete Modal (`#deleteSeriesModal` in `series.html`):** Custom modal confirmation dialog for deleting series tournaments.
6. **Create Series Modal (`#createSeriesModal` in `series.html`):** Administrative modal for configuring and publishing tournaments.
7. **Player Add/Edit Modal (`#playerModal` in `players.html`):** Administrative and managerial CRUD modal for player attributes.
8. **Team Add/Edit Modal (`#teamModal` in `teams.html`):** Administrative modal for team creation and metadata updates.
9. **Password Reset Notice:** Inline alert inside `login.html` triggered by `#forgot-btn`.
**Evidence:** Code search across `landing.html`, `teams.html`, `players.html`, `series.html`, `shell.js`.
**Status:** VERIFIED
**Notes:** None.

---

### Q68
**Answer:** 
The application was successfully run using local Python Flask and verified with a Headless Chromium automated test script (`capture_srs_screenshots.js`). Fifteen comprehensive full-screen visual screenshots were captured at 100% zoom and saved in `srs_analysis/screenshots/`:

1. `srs_analysis/screenshots/landing_guest.png` (Public landing hero, live stats, feature showcase)
2. `srs_analysis/screenshots/login_guest.png` (Authentication page with email/password inputs and remember me)
3. `srs_analysis/screenshots/signup_guest.png` (Fan registration page with confirm password)
4. `srs_analysis/screenshots/teams_guest.png` (Public teams directory cards grid)
5. `srs_analysis/screenshots/players_guest.png` (Public players registry with role filters)
6. `srs_analysis/screenshots/player_modal_guest.png` (Public player profile modal with detailed specs)
7. `srs_analysis/screenshots/series_guest.png` (Tournaments directory with participating teams)
8. `srs_analysis/screenshots/view_squad_modal_guest.png` (Tournament squad viewer modal with distribution meter)
9. `srs_analysis/screenshots/dashboard_admin.png` (Admin authenticated dashboard with overview metrics)
10. `srs_analysis/screenshots/admin_console_admin.png` (Admin console with manager accounts and invitations)
11. `srs_analysis/screenshots/admin_branding_admin.png` (Admin branding panel with live preview)
12. `srs_analysis/screenshots/profile_admin.png` (User profile page with avatar upload and password update)
13. `srs_analysis/screenshots/dashboard_manager.png` (Manager authenticated dashboard with team binding)
14. `srs_analysis/screenshots/series_manager.png` (Manager tournament view with "Select Squad" actions)
15. `srs_analysis/screenshots/squad_select_modal_manager.png` (Squad drafting modal with role mix indicators and draft controls)

All screenshots exist and are fully verified.
**Evidence:** File existence check in `srs_analysis/screenshots/` and verification run of `capture_srs_screenshots.js`.
**Status:** VERIFIED
**Notes:** None.

---
"""

with open(out_path, 'a', encoding='utf-8') as f:
    f.write(part3_content)

print("Part 3 written successfully.")
