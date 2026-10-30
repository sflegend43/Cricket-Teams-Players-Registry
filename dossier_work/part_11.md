# PART 11: API Directory

---

## 11.1 Complete Route Inventory (70 Routes: 18 Page + 52 API)

The backend server in `app.py` exposes exactly **70 routes** (18 static HTML/asset delivery routes and 52 JSON REST API endpoints).

### 1. Static HTML & Asset Delivery Routes (18 Routes)

| API ID | Method | Path | Function | Auth | Destination | Verified Caller |
|---|---|---|---|---|---|---|
| `API-001` | `GET` | `/` | `serve_root()` | Public | Serves `landing.html` | Browser address bar |
| `API-002` | `GET` | `/landing` | `serve_landing()` | Public | Serves `landing.html` | Navigation links |
| `API-003` | `GET` | `/landing.html` | `serve_landing_html()`| Public | Serves `landing.html` | `shell.js` redirects |
| `API-004` | `GET` | `/index` | `serve_index()` | Public* | Serves `index.html` (guarded client-side) | `auth.js:63` redirect |
| `API-005` | `GET` | `/index.html` | `serve_index_html()`| Public* | Serves `index.html` (guarded client-side) | `Start_App.bat` |
| `API-006` | `GET` | `/dashboard` | `serve_dashboard()`| Public* | Serves `index.html` (guarded client-side) | Browser address bar |
| `API-007` | `GET` | `/login` | `serve_login()` | Public | Serves `login.html` | `shell.js:14` redirect |
| `API-008` | `GET` | `/login.html` | `serve_login_html()`| Public | Serves `login.html` | `signup.js:113` redirect |
| `API-009` | `GET` | `/signup` | `serve_signup()` | Public | Serves `signup.html` | Navigation links |
| `API-010` | `GET` | `/signup.html` | `serve_signup_html()`| Public | Serves `signup.html` | Footer links |
| `API-011` | `GET` | `/register-manager` | `serve_reg_mgr()` | Public | Serves `register-manager.html` | Admin invitation email |
| `API-012` | `GET` | `/register-manager.html`| `serve_reg_mgr_html()`| Public | Serves `register-manager.html` | Direct URL |
| `API-013` | `GET` | `/teams` | `serve_teams()` | Public* | Serves `teams.html` (guarded client-side) | Navbar "Teams" link |
| `API-014` | `GET` | `/teams.html` | `serve_teams_html()`| Public* | Serves `teams.html` (guarded client-side) | Direct URL |
| `API-015` | `GET` | `/roster` | `serve_roster()` | Public* | Serves `roster.html` (guarded client-side) | Card "View Roster" |
| `API-016` | `GET` | `/roster.html` | `serve_roster_html()`| Public* | Serves `roster.html` (guarded client-side) | Direct URL |
| `API-017` | `GET` | `/players` | `serve_players()` | Public* | Serves `players.html` (guarded client-side) | Navbar "Players" link |
| `API-018` | `GET` | `/players.html`| `serve_players_html()`| Public* | Serves `players.html` (guarded client-side) | Direct URL |
| `API-019` | `GET` | `/series` | `serve_series()` | Public* | Serves `series.html` (guarded client-side) | Navbar "Tournaments" link |
| `API-020` | `GET` | `/series.html` | `serve_series_html()`| Public* | Serves `series.html` (guarded client-side) | Direct URL |
| `API-021` | `GET` | `/tournaments` | `serve_tournaments()`| Public* | Serves `series.html` (guarded client-side) | Direct URL |
| `API-022` | `GET` | `/admin` | `serve_admin()` | Public* | Serves `admin.html` (guarded client-side) | Navbar "Admin Console" |
| `API-023` | `GET` | `/admin.html` | `serve_admin_html()`| Public* | Serves `admin.html` (guarded client-side) | Direct URL |
| `API-024` | `GET` | `/console` | `serve_console()` | Public* | Serves `admin.html` (guarded client-side) | Direct URL |
| `API-025` | `GET` | `/profile` | `serve_profile()` | Public* | Serves `profile.html` (guarded client-side) | Dropdown "Profile" link |
| `API-026` | `GET` | `/profile.html`| `serve_profile_html()`| Public* | Serves `profile.html` (guarded client-side) | Direct URL |
| `API-027` | `GET` | `/settings` | `serve_settings()` | Public* | Serves `profile.html` (guarded client-side) | Direct URL |
| `API-028` | `GET` | `/images/uploads/<path:filename>` | `serve_upload()` | Public | Serves uploaded image file | `<img>` tags across app |

*(Note: The page route serves the raw HTML without authentication; client-side scripts `shell.js` or inline guards immediately redirect unauthenticated guests).*

---

### 2. JSON REST API Directory (52 Routes)

| API ID | Method & Path | Required Role | Request Body / Query | Success Status & Return Keys | Error Status & Exact Message | Tables Read / Written | Caller File |
|---|---|---|---|---|---|---|---|
| `API-029` | `POST /api/register` | Public | `fullname, email, password` | `200`: `{'success': true, 'message': '...'}` | 400: `fullname is required` / `Password must be 8 to 128 characters`<br>409: `An account with this email already exists`<br>429: `Too many registration attempts...` | `users` (W)<br>`audit_log` (W)<br>`change_log` (W) | `signup.js:99` |
| `API-030` | `POST /api/login` | Public | `email, password` | `200`: `{'token': ..., 'user': {...}}` | 400: `A valid email address is required`<br>401: `Invalid email or password` / `Account has been revoked...`<br>429: `Too many failed login attempts...` | `users` (R)<br>`sessions` (W)<br>`audit_log` (W) | `auth.js:45` |
| `API-031` | `POST /api/logout` | Authenticated | None (Bearer header) | `200`: `{'success': true}` | None | `sessions` (D) | `navbar.js:145` |
| `API-032` | `GET /api/me` | Authenticated | None (Bearer header) | `200`: User object | 401: `Authorization required` | `users` (R) | `profile.html:30` |
| `API-033` | `PUT /api/me` | Authenticated | `fullname`, optional `email` | `200`: `{'success': true, 'user': {...}}` | 400: `...cannot be changed`<br>409: `That email is already in use` | `users` (W)<br>`audit_log` (W)<br>`change_log` (W) | `profile.html:70` |
| `API-034` | `PUT /api/me/password` | Authenticated | `oldPassword, newPassword` | `200`: `{'success': true, 'message': '...'}` | 400: `Current password is incorrect` / `Password must be 8 to 128 characters` | `users` (W) | `profile.html:155` |
| `API-035` | `POST /api/me/avatar` | Authenticated | Multipart `file` | `200`: `{'success': true, 'avatarPath': ...}`| 400: `No file uploaded` / `Unsupported format...` / `File exceeds...` | `users` (W)<br>`change_log` (W) | `profile.html:100` |
| `API-036` | `DELETE /api/me/avatar` | Authenticated | None | `200`: `{'success': true}` | None | `users` (W)<br>`change_log` (W) | `profile.html:110` |
| `API-037` | `GET /api/auth/me` | Authenticated | None | `200`: `{'authenticated': true, 'user': {...}}`| 401: `Authorization required` | `users` (R) | **UNUSED** |
| `API-038` | `GET /api/settings` | Public | None | `200`: `{'siteName': ..., 'logoPath': ...}` | None | `app_settings` (R) | `navbar.js:35` |
| `API-039` | `PUT /api/admin/settings`| Admin | `siteName`, optional `logoPath` | `200`: `{'success': true, 'siteName': ...}`| 400: `siteName or logoPath is required` | `app_settings` (W)<br>`audit_log` (W)<br>`change_log` (W) | `admin.html:425` |
| `API-040` | `POST /api/admin/settings/logo`| Admin | Multipart `file` | `200`: `{'success': true, 'logoPath': ...}` | 400: `No file uploaded` / `Unsupported format...` | `app_settings` (W) | `admin.html:435` |
| `API-041` | `POST /api/admin/managers/invite`| Admin | `teamName, email` | `201`: `{'token': ..., 'inviteUrl': ...}` | 400: `A valid email address is required`<br>404: `Team "..." does not exist`<br>409: `...already has an active manager` / `...already has an open invitation` | `invitations` (W)<br>`audit_log` (W)<br>`change_log` (W) | `admin.html:140` |
| `API-042` | `GET /api/admin/invitations`| Admin | None | `200`: List of invitation dicts | 403: `Forbidden: role required` | `invitations` (R) | `admin.html:200` |
| `API-043` | `DELETE /api/admin/invitations/<id>`| Admin| `id` in URL | `200`: `{'success': true}` | 404: `Invitation not found`<br>409: `Cannot revoke a token that has already been used` | `invitations` (W)<br>`audit_log` (W)<br>`change_log` (W) | `admin.html:250` |
| `API-044` | `GET /api/invitations/<token>`| Public | `token` in URL | `200`: `{'valid': bool, 'teamName': ..., 'email': ...}`| None | `invitations` (R) | `register-manager.html:40` |
| `API-045` | `POST /api/register/manager`| Public | `token, fullname, password` | `201`: `{'token': ..., 'user': {...}}` | 400: `fullname is required` / `Password must be 8...`<br>409: `Invalid or expired invitation token` / `Account already exists` | `users` (W)<br>`invitations` (W)<br>`sessions` (W)<br>`audit_log` (W)<br>`change_log` (W) | `register-manager.html:110` |
| `API-046` | `GET /api/admin/managers`| Admin | None | `200`: List of manager dicts | 403: `Forbidden` | `users` (R) | `admin.html:290` |
| `API-047` | `POST /api/admin/managers/<id>/revoke`| Admin | `id` in URL | `200`: `{'success': true}` | 404: `Manager not found` | `users` (W)<br>`sessions` (D)<br>`audit_log` (W)<br>`change_log` (W) | `admin.html:315` |
| `API-048` | `POST /api/admin/managers/<id>/reinstate`| Admin | `id` in URL | `200`: `{'success': true}` | 404: `Manager not found` | `users` (W)<br>`audit_log` (W)<br>`change_log` (W) | `admin.html:325` |
| `API-049` | `DELETE /api/admin/managers/<id>`| Admin | `id` in URL | `200`: `{'success': true}` | 404: `Manager not found` | `SquadSubmission` (W)<br>`sessions` (D)<br>`users` (D)<br>`audit_log` (W)<br>`change_log` (W) | `admin.html:335` |
| `API-050` | `GET /api/teams` | Authenticated | None | `200`: List of 11 team dicts | 401: `Authorization required` | `Team` (R) | `teams.js:265` |
| `API-051` | `POST /api/teams` | Admin | `teamName, country, ...` | `200`: `{'success': true, 'team': {...}}` | 400: `teamName is required`<br>409: `A team with this name already exists` | `Team` (W)<br>`audit_log` (W)<br>`change_log` (W) | `teams.js:380` |
| `API-052` | `PUT /api/teams/<name>` | Admin | `name` in URL, fields | `200`: `{'success': true, 'team': {...}}` | 404: `Team not found` | `Team` (W)<br>`audit_log` (W)<br>`change_log` (W) | `teams.js:425` |
| `API-053` | `DELETE /api/teams/<name>`| Admin | `name` in URL | `200`: `{'success': true}` | 404: `Team not found`<br>409: `Cannot delete team: it participates in a series` / `...has players assigned` / `...has a manager account` / `...has invitations` | `Team` (D)<br>`audit_log` (W)<br>`change_log` (W) | `teams.js:460` |
| `API-054` | `POST /api/teams/<name>/flag`| Admin | Multipart `file` | `200`: `{'success': true, 'flagPath': ...}` | 400: `No file uploaded` / `Unsupported format...`<br>404: `Team not found` | `Team` (W)<br>`audit_log` (W)<br>`change_log` (W) | `teams.js:160` |
| `API-055` | `GET /api/players` | Authenticated | `role, search, team` | `200`: List of player dicts | 401: `Authorization required` | `Players` (R) | `players.js:45`, `roster.js:65` |
| `API-056` | `POST /api/players` | Manager, Admin | `playerName, playerRole, ...`| `200`: `{'success': true, 'player': {...}}` | 400: `playerName is required`<br>404: `Target team not found` | `Players` (W)<br>`change_log` (W) | `players.js:315`, `roster.js:340` |
| `API-057` | `PUT /api/players/<pid>` | Manager, Admin | `pid` in URL, fields | `200`: `{'success': true, 'player': {...}}` | 400: `No editable fields supplied`<br>403: `Forbidden: you can only manage players of your own team`<br>404: `Player not found` | `Players` (W)<br>`change_log` (W) | `players.js:360` |
| `API-058` | `DELETE /api/players/<pid>`| Manager, Admin | `pid` in URL | `200`: `{'success': true}` | 403: `Forbidden...`<br>404: `Player not found`<br>409: `Cannot delete player who is part of a finalized series squad` | `Players` (D)<br>`change_log` (W) | `players.js:405` |
| `API-059` | `PUT /api/players/<pid>/assignment`| Admin | `teamName` | `200`: `{'success': true, 'teamName': ...}`| 404: `Player not found` / `Target team not found` | `Players` (W) | **UNUSED** |
| `API-060` | `POST /api/players/<pid>/portrait`| Manager, Admin| Multipart `file` | `200`: `{'success': true, 'portraitPath': ...}`| 400: `No file uploaded` / `Unsupported format...`<br>403: `Unauthorized: you can only update portraits for your own team`<br>404: `Player not found` | `Players` (W)<br>`audit_log` (W)<br>`change_log` (W) | `players.js:380` |
| `API-061` | `GET /api/series` | Authenticated | None | `200`: List of series dicts | 401: `Authorization required` | `Series` (R)<br>`SeriesTeams` (R)<br>`SquadSubmission` (R) | `series.js:55` |
| `API-062` | `POST /api/series` | Admin | `seriesName, seriesType, teams`| `200`: `{'success': true, 'seriesID': id}` | 400: `A series requires at least 2 distinct participating teams`<br>404: `Team "..." does not exist in registry` | `Series` (W)<br>`SeriesTeams` (W)<br>`SquadSubmission` (W)<br>`audit_log` (W)<br>`change_log` (W) | `series.js:2350` |
| `API-063` | `GET /api/series/<id>` | Authenticated | `id` in URL | `200`: Series detail dict | 404: `Series not found` | `Series` (R)<br>`SeriesTeams` (R)<br>`SquadSubmission` (R) | `series.js:2100` |
| `API-064` | `PUT /api/series/<id>` | Admin | `id` in URL, fields | `200`: `{'success': true}` | 404: `Series not found` | `Series` (W)<br>`audit_log` (W)<br>`change_log` (W) | `series.js:2380` |
| `API-065` | `DELETE /api/series/<id>`| Admin | `id` in URL | `200`: `{'success': true}` | 404: `Series not found` | `Series` (D)<br>`SeriesTeams` (D)<br>`SeriesSquadPlayers` (D)<br>`SquadSubmission` (D)<br>`audit_log` (W)<br>`change_log` (W) | `series.js:2410` |
| `API-066` | `GET /api/series/<id>/squad/own`| Manager | `id` in URL | `200`: `{'teamName': ..., 'roster': [...], 'selectedIDs': [...], 'status': ...}`| 403: `Your team is not part of this series` | `SeriesTeams` (R)<br>`Players` (R)<br>`SeriesSquadPlayers` (R)<br>`SquadSubmission` (R) | `series.js:4010` |
| `API-067` | `PUT /api/series/<id>/squad/own`| Manager | `id` in URL, `playerIDs` | `200`: `{'success': true, 'status': 'draft', 'teamName': ...}`| 400: `playerIDs must be a list` / `Too many players...` / `...not in your team`<br>403: `Your team is not part...`<br>409: `Squad has already been finalized and locked` | `SeriesSquadPlayers` (W)<br>`SquadSubmission` (W)<br>`change_log` (W) | `series.js:5190` |
| `API-068` | `POST /api/series/<id>/squad/own/submit`| Manager | `id` in URL, `playerIDs` | `200`: `{'success': true, 'status': 'final', 'playerCount': ..., 'teamName': ...}`| 400: `A minimum of 11 players is required...` / `...not in your team`<br>403: `Your team is not part...`<br>409: `Squad has already been finalized and locked` | `SeriesSquadPlayers` (W)<br>`SquadSubmission` (W)<br>`audit_log` (W)<br>`change_log` (W) | `series.js:5260` |
| `API-069` | `GET /api/series/<id>/teams/<t>/squad`| Authenticated| `id, t` in URL | `200`: `{'teamName': ..., 'status': ..., 'squad': [...]}`| 404: `Team "..." does not participate in this series` | `SeriesTeams` (R)<br>`SquadSubmission` (R)<br>`SeriesSquadPlayers` (R)<br>`Players` (R) | `series.js:5910` |
| `API-070` | `GET /api/manager/squad-requests`| Manager | None | `200`: List of pending series requests | 403: `Forbidden` | `SeriesTeams` (R)<br>`SquadSubmission` (R) | **UNUSED** |
| `API-071` | `GET /api/squads` | Authenticated | None | `200`: List of squads | 401: `Authorization required` | `Squad` (R) | **UNUSED** (used in legacy logic.js only) |
| `API-072` | `POST /api/events/ticket` | Authenticated | None | `200`: `{'success': true, 'ticket': {...}}` | 401 | None | **UNUSED** (dummy stub) |
| `API-073` | `GET /api/events` | Public | None | SSE Stream (`text/event-stream`) | None | `change_log` (R) | **UNUSED** (no client SSE listener) |
| `API-074` | `GET /api/changes` | Authenticated | `since` seq | `200`: List of change dicts | 401 | `change_log` (R) | **UNUSED** (no client poller) |
| `API-075` | `GET /api/stats/overview`| Authenticated | None | `200`: `{'teams': 10, 'players': 250, 'series': 129, 'squads': 87}` | 401 | `Team, Players, Series, SquadSubmission` (R)| `index.html:45` |
| `API-076` | `POST /api/contact` | Public | `name, email, message` | `200`: `{'success': true, 'message': 'Message received'}`| 400: `name is required` | `contact_messages` (W) | `landing.html:220` |
| `API-077` | `POST /api/seed` | Admin | None | `200`: `{'success': true, 'message': 'Database seeded'}`| 403 | None | **UNUSED** |
| `API-078` | `POST /api/dev/reset` | Admin | None | `200`: `{'success': true, 'message': 'Dev reset completed'}`| 403 | Multiple (W) | **UNUSED** |

---

## 11.3 Public Endpoints Inventory (Exactly 7 Public APIs)

The following 7 API routes bypass Bearer token verification (`@access(public=True)`):
1. `POST /api/login`: Authentication credential verification.
2. `POST /api/register`: Public fan registration.
3. `GET /api/invitations/<token>`: Pre-flight invitation validation for onboarding managers.
4. `POST /api/register/manager`: Tokenized manager account creation.
5. `GET /api/settings`: Public branding parameters (`siteName`, `logoPath`).
6. `POST /api/contact`: Unauthenticated public contact message submission.
7. `GET /api/events`: Unauthenticated SSE event stream stub.

---

## 11.4 Unused / Dead Backend Endpoints (Exactly 8 Endpoints)

The following 8 endpoints are fully declared in `app.py` but have **zero callers in the active frontend JavaScript files**:
1. `GET /api/auth/me`: Redundant with `GET /api/me`.
2. `PUT /api/players/<pid>/assignment`: Redundant with `PUT /api/players/<pid>`.
3. `POST /api/events/ticket`: Dummy stub returning hardcoded ticket purchase confirmation.
4. `GET /api/events`: SSE stream endpoint without frontend `EventSource` listeners.
5. `GET /api/changes`: Outbox polling feed without frontend callers.
6. `GET /api/squads`: Queries legacy `Squad` table; replaced by `SeriesSquadPlayers`.
7. `POST /api/seed`: Empty admin seed endpoint.
8. `POST /api/dev/reset`: Dangerous developer reset endpoint.
