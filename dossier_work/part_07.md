# PART 7: Forms and Validation Catalogue

---

## 7.1 Form Register Overview

Every user input in the application is governed by client-side browser checks and strict server-side validation schemas. Where client and server rules diverge, both are explicitly documented below.

| Form ID | Form Name | Host Page | Submitting Role | Target API Endpoint | Transport Encoding |
|---|---|---|---|---|---|
| `FORM-001` | User Login | `login.html` | Guest | `POST /api/login` | `application/json` |
| `FORM-002` | Fan Self-Registration | `signup.html` | Guest | `POST /api/register` | `application/json` |
| `FORM-003` | Manager Token Onboarding | `register-manager.html` | Guest (Invited) | `POST /api/register/manager` | `application/json` |
| `FORM-004` | Public Contact Form | `landing.html` | Guest / Any | `POST /api/contact` | `application/json` |
| `FORM-005` | Profile Personal Details | `profile.html` | Authenticated | `PUT /api/me` | `application/json` |
| `FORM-006` | Change Account Password | `profile.html` | Authenticated | `PUT /api/me/password` | `application/json` |
| `FORM-007` | Avatar Photo Upload | `profile.html` | Authenticated | `POST /api/me/avatar` | `multipart/form-data` |
| `FORM-008` | Global Site Branding | `admin.html` | Admin Only | `PUT /api/admin/settings` | `application/json` |
| `FORM-009` | Issue Manager Invitation | `admin.html` | Admin Only | `POST /api/admin/managers/invite` | `application/json` |
| `FORM-010` | Create / Edit Team | `teams.html` | Admin Only | `POST/PUT /api/teams` | `application/json` |
| `FORM-011` | Upload Team Flag | `teams.html` | Admin Only | `POST /api/teams/<name>/flag` | `multipart/form-data` |
| `FORM-012` | Create / Edit Player | `players.html`, `roster.html` | Manager / Admin | `POST/PUT /api/players` | `application/json` |
| `FORM-013` | Upload Player Portrait | `players.html` | Manager / Admin | `POST /api/players/<pid>/portrait` | `multipart/form-data` |
| `FORM-014` | Create / Edit Series | `series.html` | Admin Only | `POST/PUT /api/series` | `application/json` |
| `FORM-015` | Tournament Squad Selection | `series.html` | Manager (Own Team)| `PUT/POST /api/series/<id>/squad/own` | `application/json` |

---

## 7.2 Detailed Form Specifications

### FORM-001: User Login (`login.html`)
- **DOM Container:** `<form id="loginForm">`
- **Method & Route:** `POST /api/login` (`application/json`)
- **Rate Limit:** 6 failed attempts per 60 seconds per IP+email pair (`max_attempts=6, window_sec=60`) [VERIFIED: `app.py:165`].

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `email` | `text` | Yes | Max 100 | RFC 5322 Email | Regex check: "Enter a valid email address." | `email_field`: regex `^[^@\s]+@[^@\s]+\.[^@\s]+$` -> `ApiError('A valid email address is required', 400)` | `.strip().lower()` | Used to lookup `users.email` |
| `password` | `password` | Yes | 1-128 | String | Non-empty check: "Enter your password." | `password_field`: `8 <= len(v) <= 128` -> `ApiError('Password must be 8 to 128 characters', 400)` | Raw string | Checked via `check_password_hash` |

---

### FORM-002: Fan Self-Registration (`signup.html`)
- **DOM Container:** `<form id="signupForm">`
- **Method & Route:** `POST /api/register` (`application/json`)
- **Rate Limit:** 5 registration attempts per 60 seconds per IP (`max_attempts=5, window_sec=60`) [VERIFIED: `app.py:115`].
- **Response Code:** 200 OK (does NOT return a session token) [VERIFIED: `app.py:135`].

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `fullname` | `text` | Yes | 1-100 | Clean text | Non-empty: "Enter your full name." | `str_field(..., max_len=100)` -> `ApiError('fullname is required', 400)` | `.strip()` | `users.fullname` |
| `email` | `email` | Yes | Max 100 | RFC 5322 Email | HTML5 checkValidity: "Enter a valid email address." | `email_field`: regex check -> `ApiError('A valid email address is required', 400)` | `.strip().lower()` | `users.email` (Unique check -> 409) |
| `password` | `password` | Yes | 6 client / 8 server | String | `v.length >= 6` -> "Password must be at least 6 characters." | `password_field`: `8 <= len(v) <= 128` -> `ApiError('Password must be 8 to 128 characters', 400)` | Raw string | `users.password` (PBKDF2 hash) |
| `confirm` | `password` | Yes | - | String | `v === password` -> "Passwords do not match." | Ignored by server (client-only confirmation) | N/A | Not stored |

> [!WARNING]
> **GAP-001 Confirmed Defect:** `signup.html:83` displays placeholder `"At least 6 characters"` and `signup.js:40` allows 6-character passwords. However, the backend `rbac.py:12` strictly requires 8 characters (`8 <= len(v) <= 128`). Entering a 6- or 7-character password passes client validation but crashes on the server with HTTP 400.

---

### FORM-003: Manager Token Registration (`register-manager.html`)
- **DOM Container:** `<form id="mgrRegisterForm">`
- **Method & Route:** `POST /api/register/manager` (`application/json`)
- **Rate Limit:** None.
- **Response Code:** 201 Created (auto-creates session token and returns user credentials) [VERIFIED: `app.py:385`].

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `token` | `hidden` | Yes | 43 chars | URL-safe base64 | Validated on load via `GET /api/invitations/<token>` | SHA-256 hash lookup in `invitations` -> `ApiError('Invalid or expired invitation token', 400/409)` | `.strip()` | Verified against `invitations.tokenHash` |
| `fullname` | `text` | Yes | 1-100 | Clean text | Non-empty check: "Enter full name" | `str_field(..., max_len=100)` -> `ApiError('fullname is required', 400)` | `.strip()` | `users.fullname` |
| `password` | `password` | Yes | 8-128 | String | Non-empty check: "Enter password" | `password_field`: `8 <= len <= 128` -> `ApiError('Password must be 8 to 128 characters', 400)` | Raw string | `users.password` (PBKDF2 hash) |

---

### FORM-004: Public Contact Form (`landing.html`)
- **DOM Container:** `<form id="contactForm">`
- **Method & Route:** `POST /api/contact` (`application/json`)
- **Rate Limit:** None [VERIFIED: Part 0 Conflict 4].

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `name` | `text` | Yes | 1-100 | Clean text | HTML5 `required` | `str_field(..., max_len=100)` -> `ApiError('name is required', 400)` | `.strip()` | `contact_messages.name` |
| `email` | `email` | Yes | Max 100 | RFC 5322 Email | HTML5 `required`, `type="email"` | `email_field`: regex check -> `ApiError('A valid email address is required', 400)` | `.strip().lower()` | `contact_messages.email` |
| `message` | `textarea`| Yes | 1-1000 | Clean text | HTML5 `required` | `str_field(..., max_len=1000)` -> `ApiError('message is required', 400)` | `.strip()` | `contact_messages.message` |

---

### FORM-005: User Profile Update (`profile.html`)
- **DOM Container:** `<form id="profilePersonalForm">`
- **Method & Route:** `PUT /api/me` (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `fullname` | `text` | Yes | 1-100 | Clean text | Non-empty check | `str_field(..., max_len=100)` -> `ApiError('fullname is required', 400)` | `.strip()` | `users.fullname` |
| `email` | `email` | No | Max 100 | RFC 5322 Email | Valid email if provided | `email_field`: regex check; checks duplicate -> `ApiError('That email is already in use', 409)` | `.strip().lower()` | `users.email` |
| `role`, `teamName`, `status` | - | No | - | - | Hidden / Absent | Forbidden key check: `{'role','teamName','status'} & data.keys()` -> `ApiError('...cannot be changed', 400)` | Rejected | Rejected |

---

### FORM-006: User Password Change (`profile.html`)
- **DOM Container:** `<form id="profilePasswordForm">`
- **Method & Route:** `PUT /api/me/password` (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `oldPassword` | `password` | Yes | 1-128 | String | Non-empty check | `check_password_hash(user['password'], old_pw)` -> `ApiError('Current password is incorrect', 400)` | Raw string | Checked against current hash |
| `newPassword` | `password` | Yes | 8-128 | String | Min 8 chars check | `password_field`: `8 <= len <= 128` -> `ApiError('Password must be 8 to 128 characters', 400)` | Raw string | `users.password` (re-hashed with PBKDF2) |

---

### FORM-007: Avatar Upload (`profile.html`)
- **DOM Container:** File input `#avatar-file`
- **Method & Route:** `POST /api/me/avatar` (`multipart/form-data`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `file` | `file` | Yes | Max 3 MB | PNG, JPG, JPEG, WEBP | `accept="image/*"` | Pillow `img.verify()`, size `<= 3 * 1024 * 1024`. SVG rejected -> `ApiError('Unsupported format...', 400)` | Strips EXIF, resizes to max 512x512 via LANCZOS | Saved to `images/uploads/avatars/<uuid>.jpg/png`; path stored in `users.avatarPath` |

---

### FORM-008: Site Branding Settings (`admin.html`)
- **DOM Container:** `<form id="brandingForm">`
- **Method & Route:** `PUT /api/admin/settings` (`application/json`) and `POST /api/admin/settings/logo` (`multipart/form-data`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `siteName` | `text` | No | 1-60 | String | Max length 60 | `str_field(..., max_len=60)` -> `ApiError('siteName is required', 400)` | `.strip()` | `app_settings` (key `'siteName'`) |
| `file` (Logo) | `file` | No | Max 3 MB | PNG, JPG, JPEG, WEBP | `accept="image/*"` | Pillow verification, size `<= 3 MB` | Strips EXIF, resizes to max 512x512 | Saved to `images/uploads/branding/<uuid>.png`; key `'logoPath'` in `app_settings` |

---

### FORM-009: Manager Invitation (`admin.html`)
- **DOM Container:** `<form id="inviteForm">`
- **Method & Route:** `POST /api/admin/managers/invite` (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `teamName` | `select` | Yes | Matches Team | Canonical team name | Dropdown selection | Validates team exists in `Team` table; checks active manager -> 409; checks open invite -> 409 | Exact case | `invitations.teamName` |
| `email` | `email` | Yes | Max 100 | RFC 5322 Email | Regex validation | `email_field`: regex check -> `ApiError('A valid email address is required', 400)` | `.strip().lower()` | `invitations.email` |

---

### FORM-010: Create / Edit Team (`teams.html`)
- **DOM Container:** Forms inside `#addTeamModal` and `#editTeamModal`
- **Method & Route:** `POST /api/teams` (Create), `PUT /api/teams/<name>` (Edit) (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `teamName` | `text` | Yes | 1-80 | String | Non-empty check | `str_field(..., max_len=80)` -> Unique check -> `ApiError('A team with this name already exists', 409)` | `.strip()` | `Team.teamName` (Primary Key) |
| `country` | `text` | Yes | 1-80 | String | Non-empty check | `str_field(..., max_len=80)` -> `ApiError('country is required', 400)` | `.strip()` | `Team.country` |
| `teamType` | `select` | No | - | 'National', 'Club' | Dropdown | Allowed: 'National', 'Franchise', 'Club' -> Defaults to 'National' | Clean string | `Team.teamType` |
| `headCoach` | `text` | No | Max 80 | String | - | Optional `str_field(..., max_len=80)` | `.strip()` or NULL | `Team.headCoach` |
| `managerName`| `text` | No | Max 80 | String | - | Optional `str_field(..., max_len=80)` | `.strip()` or NULL | `Team.managerName` |

---

### FORM-012: Create / Edit Player (`players.html`, `roster.html`)
- **DOM Container:** Forms inside `#addModal`, `#editModal`, `#addPlayerModal`
- **Method & Route:** `POST /api/players` (Create), `PUT /api/players/<pid>` (Edit) (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Values | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `playerName` | `text` | Yes | 1-100 | String | Non-empty check | `str_field(..., max_len=100)` -> `ApiError('playerName is required', 400)` | `.strip()` | `Players.playerName` |
| `playerRole` | `select` | Yes | 4 roles | `Batsman`, `Bowler`, `AllRounder`, `WicketKeeper` | Dropdown | Validates against allowed set -> Defaults to `'Batsman'` | PascalCase string | `Players.playerRole` |
| `battingStyle` | `select` | No | 2 styles | `Right-Hand`, `Left-Hand` | Dropdown | String check | Clean string | `Players.battingStyle` |
| `bowlingStyle` | `text` | No | Max 80 | Free text | Placeholder guide | Optional string | `.strip()` | `Players.bowlingStyle` |
| `battingPosition`| `select`| No | 4 codes | `TOP_ORDER`, `MIDDLE_ORDER`, `LOWER_ORDER`, `TAIL` | Dropdown | `normalize_batting_pos()` maps code; `display_batting_pos()` maps label | Synchronizes code and label | `Players.battingPosition` & `Players.battingOrder` |
| `teamName` | `select` | No | Matches Team| Canonical team name | Dropdown (Admin only) | If Manager: forced to `g.user['teamName']`. If Admin: validated against `Team` | Canonical casing | `Players.teamName` |

---

### FORM-014: Create / Edit Tournament Series (`series.html`)
- **DOM Container:** Form inside `#seriesFormModal`
- **Method & Route:** `POST /api/series` (Create), `PUT /api/series/<id>` (Edit) (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `seriesName` | `text` | Yes | 1-120 | String | Non-empty check | `str_field(..., max_len=120)` -> `ApiError('seriesName is required', 400)` | `.strip()` | `Series.seriesName` |
| `seriesType` | `select` | No | Max 50 | 'Tournament', 'Bilateral' | Dropdown | Defaults to 'Tournament' | Clean string | `Series.seriesType` |
| `teams` | `checkboxes`| Yes | Min 2 teams| List of team names | Checks at least 2 teams selected | Checks `isinstance(list)` and `len >= 2` distinct valid teams -> `ApiError('A series requires at least 2 distinct participating teams', 400)` | Resolves canonical casing | `SeriesTeams` (inserts 1 row per team); `Series.teamsCount` |

---

### FORM-015: Tournament Squad Submission (`series.html: #squadSelectModal`)
- **DOM Container:** Split selection workbench in `#squadSelectModal`
- **Method & Route:**
  - Save Draft: `PUT /api/series/<id>/squad/own` (`application/json`)
  - Finalize Squad: `POST /api/series/<id>/squad/own/submit` (`application/json`)

| Field Name | Type | Req? | Limits | Allowed Format | Client Validation Rule | Server Validation Rule & Message | Normalisation | Storage Target |
|---|---|:---:|---|---|---|---|---|---|
| `playerIDs` | `checkbox list` | Yes | Draft: 0-25<br>Final: 11-25 (Client) / 11-30 (Server) | List of player ID strings | - Client checks max 25.<br>- On Final: Client checks min 11.<br>- On Final: Client checks at least 1 WicketKeeper (`cntWk >= 1`). | `clean_player_ids`: rejects duplicates, non-strings.<br>- Rejects `len > 30` -> 400.<br>- Checks team ownership -> 400.<br>- On Final: checks `len < 11` -> 400.<br>- **DOES NOT check wicketkeeper.** | Validates all IDs belong to enrolled team | `SeriesSquadPlayers` (deletes old, inserts new rows); updates `SquadSubmission.status` |
