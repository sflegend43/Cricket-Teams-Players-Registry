# Part 2: Section 3 (Q23-Q34), Section 4 (Q35-Q40), Section 5 (Q41-Q49)
import os

out_path = os.path.join('srs_analysis', 'ANSWERS.md')

part2_content = """
## SECTION 3: Authentication, sessions, security

### Q23
**Answer:** Password hashing is performed by `hash_password(pw)` in `rbac.py` using `werkzeug.security.generate_password_hash(pw, method='pbkdf2:sha256')`. Stored hashes in `cricket_stats.db` exhibit two distinct prefix patterns:
1. Seed users created during early migration/seed runs have scrypt hashes starting with: `scrypt:32768:8:1$...`
2. Users created or updated via application runtime methods have PBKDF2-SHA256 hashes starting with: `pbkdf2:sha256:...`
Password verification uses `werkzeug.security.check_password_hash(user['password'], password)` in `rbac.py` and `app.py`, which transparently validates both format algorithms.
**Evidence:** `rbac.py:97-98`:
```python
def hash_password(pw):
    return generate_password_hash(pw, method='pbkdf2:sha256')
```
SQL query: `SELECT email, substr(password, 1, 20) FROM users LIMIT 3;` yields:
- `admin@cricket.com`: `scrypt:32768:8:1$y`
- `sflegend43@gmail.com`: `scrypt:32768:8:1$z`
**Status:** VERIFIED
**Notes:** None.

---

### Q24
**Answer:** 
- **Token Generation:** The login session token is generated using Python's `secrets.token_urlsafe(32)` producing a 43-character URL-safe raw string.
- **Database Storage:** The database does **not** store the raw token. It stores a SHA-256 hexadecimal hash `thash = hashlib.sha256(raw_token.strip().encode('utf-8')).hexdigest()` in `sessions.tokenHash`.
- **Client Storage:** The frontend client stores the session token and user profile in browser `localStorage`:
  - `localStorage.setItem('cricketToken', data.token)` (raw 32-byte url-safe token)
  - `localStorage.setItem('cricketUser', JSON.stringify(data.user))` (public user payload with embedded `token`)
- **Transmission:** On every subsequent authenticated HTTP request, the client sends the raw token via standard HTTP Authorization Bearer header: `Authorization: Bearer <raw_token>`.
**Evidence:** 
- Backend generation and hashing: `rbac.py:132-143`:
```python
def hash_token(raw_token):
    return hashlib.sha256(raw_token.strip().encode('utf-8')).hexdigest()

def create_session(conn, user_id, user_agent=None):
    raw_token = secrets.token_urlsafe(32)
    thash = hash_token(raw_token)
    expires_at = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
    conn.execute('''
        INSERT INTO sessions (tokenHash, userID, expiresAt, userAgent, lastSeen)
        VALUES (?, ?, ?, ?, datetime('now'))
    ''', (thash, user_id, expires_at, user_agent or ''))
    return raw_token
```
- Client storage: `login.js:123-125` and `auth.js:55-57`.
- Header transmission: `roster.js:11-13`, `players.js:15-18`, `teams.js:15-18`:
```javascript
function authHeaders() {
    const token = getToken();
    return token ? { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' } : { 'Content-Type': 'application/json' };
}
```
**Status:** VERIFIED
**Notes:** None.

---

### Q25
**Answer:** 
- **Exact Duration:** Initial session lifetime is exactly 7 days (`datetime.timedelta(days=7)`).
- **Sliding Expiry:** **Yes**, sliding expiry is explicitly implemented in `rbac.py:171-176`. When a session token is resolved via `resolve_session()`, if its `lastSeen` timestamp is older than 1 hour (`lastSeen < datetime('now', '-1 hour')`), the database executes:
  `UPDATE sessions SET lastSeen = datetime('now'), expiresAt = datetime('now', '+7 days') WHERE tokenHash = ?`.
- **What happens on expiry:** If `row['expiresAt'] < now_str`, the expired row is immediately deleted from the database (`DELETE FROM sessions WHERE tokenHash = ?`), the function returns `None`, and the request fails with HTTP 401 Unauthorized (`{"error": "Session expired"}`).
**Evidence:** `rbac.py:165-177`:
```python
# Check expiry
now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
if row['expiresAt'] < now_str:
    conn.execute("DELETE FROM sessions WHERE tokenHash = ?", (thash,))
    return None

# Sliding expiry (B20): in the session resolver, update only when stale (> 1 hour)
conn.execute('''
    UPDATE sessions
    SET lastSeen = datetime('now'), expiresAt = datetime('now', '+7 days')
    WHERE tokenHash = ? AND lastSeen < datetime('now', '-1 hour')
''', (thash,))
```
**Status:** VERIFIED
**Notes:** None.

---

### Q26
**Answer:** 
- **Server Action:** When `POST /api/logout` is called, `rbac.py:revoke_session` hashes the incoming Bearer token and permanently removes the matching session row from the `sessions` table (`DELETE FROM sessions WHERE tokenHash = ?`).
- **Client Action:** The client removes all authentication keys from `localStorage`:
  - `localStorage.removeItem('cricketUser')`
  - `localStorage.removeItem('cricketToken')`
- **Landing Destination:** **Every role (Admin, Manager, Fan) redirects directly to `login.html`**. If unauthenticated users attempt to access `index.html` (the authenticated app shell), `shell.js:43` redirects them to `landing.html`.
**Evidence:** 
- Backend: `app.py:165-170` and `rbac.py:180-183`.
- Client logout handler: `navbar.js:207-223`:
```javascript
function logout() {
    const token = getToken();
    if (token) {
        fetch('/api/logout', {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + token }
        }).finally(() => {
            localStorage.removeItem('cricketUser');
            localStorage.removeItem('cricketToken');
            window.location.href = 'login.html';
        });
    } else {
        localStorage.removeItem('cricketUser');
        localStorage.removeItem('cricketToken');
        window.location.href = 'login.html';
    }
}
```
- Shell guard: `shell.js:43`:
```javascript
if (!getUser()) window.location.href = 'landing.html';
```
**Status:** VERIFIED
**Notes:** None.

---

### Q27
**Answer:** 
- **Token Generation:** Generated via `secrets.token_urlsafe(32)` (32 random bytes converted to a 43-character URL-safe string).
- **Database Storage:** Stored as a SHA-256 hex digest (`hash_token(raw)`) in `invitations.tokenHash`. The raw token is never persisted in SQLite.
- **Expiry Duration:** Exactly 3 days (72 hours), generated in SQL via `datetime('now', '+3 days')`.
- **Single-Use Enforcement:** Enforced by atomic SQL check-and-update. During manager registration (`app.py:505-510`), the server executes `UPDATE invitations SET usedAt = datetime('now') WHERE id = ? AND usedAt IS NULL AND revokedAt IS NULL`. If `cursor.rowcount != 1`, it immediately raises HTTP 409 `'This invitation has already been used'`.
- **Revocation:** Admin can revoke anytime via `DELETE /api/admin/invitations/<id>`, which sets `revokedAt = datetime('now')`. Stale expired invitations are also auto-revoked upon generating a new invitation for that team (`app.py:337-341`).
- **Email Enforcement & Differing Email:** In `register-manager.html`, the email input field is `disabled` and auto-populated from `/api/invitations/<token>`. Crucially, backend `register_manager()` (`app.py:490-525`) **does not accept an email parameter from the client payload**. It directly injects `inv['email']` from the validated database invitation record into the new user row. Therefore, it is architecturally impossible for a registrant to supply or register with a differing email.
**Evidence:** `app.py:357-362`, `app.py:388-398`, `app.py:460-485`, `app.py:505-520`.
**Status:** VERIFIED
**Notes:** None.

---

### Q28
**Answer:** 
Validation rules, exact failure error messages, and HTTP status codes:
1. **Fan Registration (`POST /api/register`):**
   - Non-JSON body: `'Request body must be JSON'` (HTTP 400).
   - Rate limit (> 5 attempts/min per IP): `'Too many registration attempts. Please wait a minute.'` (HTTP 429).
   - Missing/blank full name: `'Full name is required'` (HTTP 400) or `'fullname must be at most 100 characters'` (HTTP 400).
   - Missing/invalid email format: `'A valid email address is required'` (HTTP 400).
   - Duplicate email (case-insensitive check via `SELECT 1 FROM users WHERE email = ? COLLATE NOCASE`): `'That email already belongs to an existing account'` (HTTP 409).
   - Missing/invalid password: `'Password must be 8 to 128 characters'` (HTTP 400).
2. **Manager Registration (`POST /api/register/manager`):**
   - Non-JSON body: `'Request body must be JSON'` (HTTP 400).
   - Missing token: `'token is required'` (HTTP 400).
   - Missing full name: `'fullname is required'` (HTTP 400).
   - Missing/invalid password: `'Password must be 8 to 128 characters'` (HTTP 400).
   - Invalid, revoked, or expired token: `'Invalid or expired invitation token'` (HTTP 400).
   - Already used token: `'This invitation has already been used'` (HTTP 409).
   - Integrity conflict on user insertion: `'This email is already registered or the team already has a manager'` (HTTP 409).
**Evidence:** `app.py:105-131`, `app.py:488-525`, `rbac.py:73-95`.
**Status:** VERIFIED
**Notes:** In `signup.html`, the client HTML input placeholder states `"At least 6 characters"`, but the backend strictly rejects any password shorter than 8 characters with `'Password must be 8 to 128 characters'` (HTTP 400).

---

### Q29
**Answer:** 
- **Confirm-password field on fan registration:** **YES.** `signup.html` contains `<label for="confirm">Confirm password</label>` and `<input type="password" name="confirm" id="confirm" ...>`.
- **Complete Input List:**
  - `signup.html`:
    1. Label: `"Full name"` | ID: `fullname` | Type: `text` | Placeholder: `"Your Name"`
    2. Label: `"Email address"` | ID: `email` | Type: `email` | Placeholder: `"you@example.com"`
    3. Label: `"Password"` | ID: `password` | Type: `password` | Placeholder: `"At least 6 characters"`
    4. Label: `"Confirm password"` | ID: `confirm` | Type: `password` | Placeholder: `"Re-enter your password"`
  - `register-manager.html`:
    1. Label: `"Assigned Cricket Team"` | ID: `assigned-team` | Type: `text` | Placeholder: `""` (Disabled/read-only)
    2. Label: `"Invited Email Address"` | ID: `invited-email` | Type: `text` | Placeholder: `""` (Disabled/read-only)
    3. Label: `"Your Full Name"` | ID: `fullname` | Type: `text` | Placeholder: `"e.g. Jason Gillespie"`
    4. Label: `"Set Password (minimum 8 characters)"` | ID: `password` | Type: `password` | Placeholder: `""`
    5. Label: `"Confirm Password"` | ID: `confirm-password` | Type: `password` | Placeholder: `""`
**Evidence:** `signup.html:64-84`, `register-manager.html:95-125`.
**Status:** VERIFIED
**Notes:** None.

---

### Q30
**Answer:** 
Exact error/success responses for login (`POST /api/login`):
- **Missing or non-JSON payload:** `{"error": "Request body must be JSON"}` (HTTP 400).
- **Missing or invalid email syntax:** `{"error": "A valid email address is required"}` (HTTP 400).
- **Missing or short password (<8 or >128 chars):** `{"error": "Password must be 8 to 128 characters"}` (HTTP 400).
- **Rate limiting (> 6 failed attempts/min):** `{"error": "Too many failed login attempts. Please wait a minute."}` (HTTP 429).
- **Wrong email or wrong password:** `{"error": "Invalid credentials"}` (HTTP 401).
  *(Frontend displays: `"Incorrect email or password."` via `login.js:120`)*.
- **Revoked account (`status != 'active'`):** `{"error": "Account has been revoked. Contact administrator."}` (HTTP 401).
- **Expired session token (on subsequent API calls):** `{"error": "Session expired"}` (HTTP 401) via `rbac.py:270`.
- **Successful login:** HTTP 200 with JSON payload:
  ```json
  {
    "token": "<raw_session_token_32_bytes>",
    "user": {
      "id": 1,
      "fullname": "System Administrator",
      "email": "admin@cricket.com",
      "role": "admin",
      "teamName": null,
      "status": "active",
      "avatarPath": null,
      "created": "...",
      "lastLogin": "..."
    }
  }
  ```
**Evidence:** `app.py:134-162`, `rbac.py:260-275`, `login.js:110-128`.
**Status:** VERIFIED
**Notes:** None.

---

### Q31
**Answer:** 
Immediately after a successful login, **ALL roles (Admin, Manager, Fan) are redirected by frontend JavaScript to `index.html`** (the logged-in dashboard). Role differentiation occurs dynamically inside `index.html` and `navbar.js`, which inspects `localStorage.getItem('cricketUser')` and renders role-specific UI badges, links, and console buttons.
**Evidence:** 
- `login.js:127`:
```javascript
localStorage.setItem('cricketUser', JSON.stringify(data.user));
localStorage.setItem('cricketToken', data.token);
persistEmail();
window.location.href = 'index.html';
```
- `auth.js:58`:
```javascript
localStorage.setItem('cricketUser', JSON.stringify(data.user));
localStorage.setItem('cricketToken', data.token);
window.location.href = 'index.html';
```
- `navbar.js:154-164`:
```javascript
if (normRole === 'admin') {
    roleSpecificActions = '<a class="cr-btn cr-btn-o cr-btn-role" href="admin.html" title="Admin Console">' + icon('admin', 16) + '<span>Console</span></a>';
} else if (normRole === 'manager') {
    const team = user.teamName || 'Pakistan Cricket Team';
    roleSpecificActions = '<a class="cr-btn cr-btn-o cr-btn-role" href="roster.html?team=' + encodeURIComponent(team) + '" title="My Team Roster">' + icon('team', 16) + '<span>My Team</span></a>';
}
```
**Status:** VERIFIED
**Notes:** None.

---

### Q32
**Answer:** 
- **Rate limiting / Login-attempt limiting:** **YES.** Built-in in-memory sliding window throttling is implemented in `rbac.py:103-112`:
  - `POST /api/login`: 6 attempts per 60 seconds per `login_{ip}_{email}` (`app.py:141-143`).
  - `POST /api/register`: 5 attempts per 60 seconds per `register_{ip}` (`app.py:111-113`).
  - `POST /api/contact`: 3 attempts per 300 seconds per `contact_{ip}` (`app.py:1502`).
- **CSRF Protection:** **NO dedicated CSRF token mechanism exists.** CSRF attacks are mitigated architecturally because authentication is stateless and carried exclusively via the `Authorization: Bearer <token>` HTTP header rather than automatic ambient browser cookies.
- **CORS Configuration:** **NO CORS headers are configured.** `Flask-CORS` is not installed; all application routes run same-origin.
- **Security Headers:** **NO security headers are configured.** There is no CSP (`Content-Security-Policy`), HSTS (`Strict-Transport-Security`), `X-Frame-Options`, or `X-Content-Type-Options` header added to responses.
**Evidence:** `rbac.py:103-115`, `app.py:141-143`, `app.py:111-113`, and absence of `@app.after_request` header injectors.
**Status:** VERIFIED
**Notes:** None.

---

### Q33
**Answer:** 
**YES, every SQL statement with user-supplied values is parameterised.** No user input is ever concatenated or interpolated directly into SQL syntax.
There are exactly two dynamic SQL builders in `app.py` (`update_player` at line 814 and `delete_player` at line 838):
1. In `update_player(pid)`: `cur = conn.execute(f'UPDATE Players SET {sets} WHERE playerID = ? AND {scope_sql}', (*fields.values(), pid, *scope_args))`
   - `{sets}` is generated strictly from static allowlisted column keys (`k in PLAYER_EDITABLE`), mapping each key to `f'{k} = ?'`.
   - `{scope_sql}` is generated strictly by `player_scope(g.user)` returning hardcoded `'1=1'` or `'teamName = ?'`.
   - All actual values are passed as parameterized bound variables `(*fields.values(), pid, *scope_args)`.
2. In `delete_player(pid)`: `cur = conn.execute(f'DELETE FROM Players WHERE playerID = ? AND {scope_sql}', (pid, *scope_args))`
   - `{scope_sql}` is hardcoded from `player_scope()`, and `pid` and `scope_args` are passed as bound parameter values.
Zero SQL injection vectors exist.
**Evidence:** `app.py:792-843`, `rbac.py:48-52`.
**Status:** VERIFIED
**Notes:** None.

---

### Q34
**Answer:** 
- **Protection on `/api/seed` and `/api/dev/reset`:** **YES.** Both routes are strictly gated by `@access('admin')` (`app.py:1512` and `app.py:1518`). Unauthenticated guests receive HTTP 401; logged-in fans and managers receive HTTP 403 Forbidden (`{"error": "Forbidden"}`).
- **Unauthenticated routes that modify data:** There are exactly four public routes (`@access(public=True)`) that write to the database, each serving an intended public onboarding or communication purpose:
  1. `POST /api/register` (Fan registration; creates a user row in `users`).
  2. `POST /api/login` (Authentication; updates `users.lastLogin`, creates a session row in `sessions`, and records an audit log).
  3. `POST /api/register/manager` (Manager registration; requires a valid cryptographic invitation token; marks invitation as used, creates user row, and creates session).
  4. `POST /api/contact` (Contact form; inserts message into `contact_messages` table).
All other mutating endpoints (`POST`, `PUT`, `DELETE`) require authenticated bearer tokens with appropriate role authorization.
**Evidence:** `app.py:105`, `134`, `488`, `1498`, `1512`, `1518`.
**Status:** VERIFIED
**Notes:** None.

---

## SECTION 4: Roles and permissions

### Q35
**Answer:** 
The application registers 70 total route mappings in `app.py` (18 HTML/static endpoints and 52 API endpoints). The complete route directory is presented below:

| Line | Method | Path | Function Name | Auth Decorator | Required Role(s) |
|---|---|---|---|---|---|
| 55 | GET | `/` | `serve_root` | None | Public |
| 59-60 | GET | `/landing`, `/landing.html` | `serve_landing` | None | Public |
| 64-65 | GET | `/dashboard`, `/index.html` | `serve_dashboard` | None | Public |
| 69-70 | GET | `/roster`, `/roster.html` | `serve_roster` | None | Public |
| 74 | GET | `/teams/<path:team_name>/roster` | `serve_team_roster_route` | None | Public |
| 78-79 | GET | `/series`, `/series.html` | `serve_series` | None | Public |
| 83 | GET | `/favicon.ico` | `favicon` | None | Public |
| 87-88 | GET | `/admin`, `/admin.html` | `serve_admin` | None | Public |
| 92-93 | GET | `/profile`, `/profile.html` | `serve_profile` | None | Public |
| 97-98 | GET | `/register-manager`, `/register-manager.html` | `serve_register_manager` | None | Public |
| 105 | POST | `/api/register` | `register` | `@access(public=True)` | Public |
| 134 | POST | `/api/login` | `login` | `@access(public=True)` | Public |
| 165 | POST | `/api/logout` | `logout` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 173 | GET | `/api/me` | `get_me_profile` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 174 | GET | `/api/auth/me` | `get_me_profile` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 179 | PUT | `/api/me` | `update_me_profile` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 201 | PUT | `/api/me/password` | `change_password` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 221 | POST | `/api/me/avatar` | `upload_avatar` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 240 | DELETE | `/api/me/avatar` | `delete_avatar` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 251 | GET | `/api/settings` | `get_public_settings` | `@access(public=True)` | Public |
| 262 | PUT | `/api/admin/settings` | `update_branding_settings` | `@access('admin')` | Admin |
| 285 | POST | `/api/admin/settings/logo` | `upload_branding_logo` | `@access('admin')` | Admin |
| 311 | GET | `/api/admin/managers` | `list_managers` | `@access('admin')` | Admin |
| 323 | POST | `/api/admin/managers/invite` | `invite_manager` | `@access('admin')` | Admin |
| 375 | GET | `/api/admin/invitations` | `list_invitations` | `@access('admin')` | Admin |
| 388 | DELETE | `/api/admin/invitations/<int:invite_id>` | `revoke_invitation` | `@access('admin')` | Admin |
| 400 | POST | `/api/admin/managers/<int:manager_id>/revoke` | `revoke_manager` | `@access('admin')` | Admin |
| 416 | POST | `/api/admin/managers/<int:manager_id>/reinstate` | `reinstate_manager` | `@access('admin')` | Admin |
| 438 | DELETE | `/api/admin/managers/<int:manager_id>` | `delete_manager` | `@access('admin')` | Admin |
| 459 | GET | `/api/invitations/<token>` | `validate_invitation` | `@access(public=True)` | Public |
| 488 | POST | `/api/register/manager` | `register_manager` | `@access(public=True)` | Public |
| 529 | GET | `/api/teams` | `list_teams` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 536 | POST | `/api/teams` | `create_team` | `@access('admin')` | Admin |
| 560 | GET | `/api/teams/<name>` | `get_team_detail` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 572 | PUT | `/api/teams/<name>` | `update_team` | `@access('admin')` | Admin |
| 598 | DELETE | `/api/teams/<name>` | `delete_team` | `@access('admin')` | Admin |
| 622 | POST | `/api/teams/<name>/flag` | `upload_team_flag` | `@access('admin')` | Admin |
| 683 | GET | `/api/players` | `list_players` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 722 | POST | `/api/players` | `create_player` | `@access('admin', 'manager')` | Admin, Manager (scoped) |
| 773 | GET | `/api/players/<pid>` | `get_player` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 792 | PUT | `/api/players/<pid>` | `update_player` | `@access('admin', 'manager')` | Admin, Manager (scoped) |
| 821 | DELETE | `/api/players/<pid>` | `delete_player` | `@access('admin', 'manager')` | Admin, Manager (scoped) |
| 844 | POST | `/api/players/<pid>/portrait` | `upload_player_portrait` | `@access('admin', 'manager')` | Admin, Manager (scoped) |
| 870 | PUT | `/api/players/<pid>/assignment` | `reassign_player` | `@access('admin')` | Admin |
| 979 | GET | `/api/series` | `list_series` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 1030 | POST | `/api/series` | `create_series` | `@access('admin')` | Admin |
| 1079 | GET | `/api/series/<int:series_id>` | `get_series_detail` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 1136 | PUT | `/api/series/<int:series_id>` | `update_series` | `@access('admin')` | Admin |
| 1202 | DELETE | `/api/series/<int:series_id>` | `delete_series` | `@access('admin')` | Admin |
| 1223 | GET | `/api/series/<int:series_id>/squad/own` | `get_own_squad` | `@access('manager')` | Manager (own team) |
| 1257 | PUT | `/api/series/<int:series_id>/squad/own` | `save_own_squad_draft` | `@access('manager')` | Manager (own team) |
| 1265 | POST | `/api/series/<int:series_id>/squad/own/submit` | `submit_own_squad_final` | `@access('manager')` | Manager (own team) |
| 1273 | GET | `/api/series/<int:series_id>/teams/<path:team_name>/squad` | `view_series_squad_readonly` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin (drafts private) |
| 1319 | GET | `/api/manager/squad-requests` | `manager_squad_requests` | `@access('manager')` | Manager |
| 1337 | POST | `/api/events/ticket` | `issue_events_ticket` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 1351 | GET | `/api/events` | `events_stream` | `@access(public=True)` | Public (ticket-gated) |
| 1425 | GET | `/api/changes` | `poll_changes` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 1470 | GET | `/api/stats/overview` | `stats_overview` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 1485 | GET | `/api/squads` | `list_squads` | `@access('fan', 'manager', 'admin')` | Fan, Manager, Admin |
| 1498 | POST | `/api/contact` | `handle_contact` | `@access(public=True)` | Public |
| 1512 | POST | `/api/seed` | `admin_seed` | `@access('admin')` | Admin |
| 1518 | POST | `/api/dev/reset` | `dev_reset` | `@access('admin')` | Admin |
| 1527 | GET | `/<path:path>` | `serve_file` | None | Public |

**Evidence:** Code inspection of `app.py:55-1532`.
**Status:** VERIFIED
**Notes:** None.

---

### Q36
**Answer:** 
The real permission matrix for Guest, Fan, Manager, and Admin:

| Action | Guest | Fan | Manager | Admin | Enforcement Layer | Notes |
|---|---|---|---|---|---|---|
| Browse teams/players/series | Allowed (UI & API) | Allowed | Allowed | Allowed | Frontend & Backend | `GET /api/teams`, `players`, `series` accept logged-in roles; guest views public pages. |
| View player modal | Allowed | Allowed | Allowed | Allowed | Frontend | Reads client-side in-memory `allPlayers` array. |
| View series squad | Allowed (Final only) | Allowed (Final only) | Allowed (Final for rival, Draft for own) | Allowed (All) | Backend (`app.py:1292`, `can_view_squad`) | Draft squads return empty list `[]` to unauthorized viewers. |
| Submit contact message | Allowed | Allowed | Allowed | Allowed | Backend (`app.py:1498`) | Public endpoint with rate limit. |
| Edit own profile/password/avatar | Denied | Allowed | Allowed | Allowed | Backend (`app.py:179, 201, 221`) | Gated by session identity `g.user['id']`. |
| Receive notifications | Denied | Denied | Allowed (via API) | Denied | Backend (`/api/manager/squad-requests`) | Dynamic squad requests API; no UI panel. |
| Draft squad | Denied | Denied | Allowed (own team only) | Denied | Backend (`app.py:1257`) | Gated to `@access('manager')` for enrolled team. |
| Submit / lock squad | Denied | Denied | Allowed (own team only) | Denied | Backend (`app.py:1265`) | Permanent lock. |
| Create invitation | Denied | Denied | Denied | Allowed | Backend (`app.py:323`) | `@access('admin')`. |
| Revoke/reinstate/delete manager | Denied | Denied | Denied | Allowed | Backend (`app.py:400, 416, 438`) | `@access('admin')`. |
| Create/edit/delete team | Denied | Denied | Denied | Allowed | Backend (`app.py:536, 572, 598`) | `@access('admin')`. |
| Create/edit/delete player | Denied | Denied | Allowed (own team only) | Allowed (any team) | Backend (`app.py:722, 792, 821`) | `player_scope(g.user)` enforces ownership for manager. |
| Reassign player team | Denied | Denied | Denied | Allowed | Backend (`app.py:870`) | `@access('admin')`. |
| Upload portrait/flag | Denied | Denied | Allowed (portrait, own team) | Allowed (both) | Backend (`app.py:622, 844`) | Manager cannot upload team flags. |
| Create/edit/delete series | Denied | Denied | Denied | Allowed | Backend (`app.py:1030, 1136, 1202`) | `@access('admin')`. |
| View audit log | Denied | Denied | Denied | Denied (No UI) | Database only | Written to `audit_log`, but NO UI/API viewer exists. |
| View admin statistics | Denied | Denied | Denied | Allowed | Frontend & Backend (`/api/admin/managers`) | Manager coverage cards on `admin.html`. |
| Reseed database | Denied | Denied | Denied | Allowed | Backend (`app.py:1512`) | `@access('admin')`. |

**Evidence:** `app.py:165-1520`, `rbac.py:30-65`.
**Status:** VERIFIED
**Notes:** None.

---

### Q37
**Answer:** 
- **Can a manager call `PUT /api/players/<pid>`?** **YES**, but **only for players of their own team**.
- **Conditions Enforced:**
  1. **Forbidden Field Stripping (`app.py:797-799`):** If `g.user['role'] == 'manager'`, the fields `'teamName'`, `'country'`, and `'playerNationality'` are unconditionally deleted from the update payload. A manager cannot reassign a player to another team or alter nationality.
  2. **Team Ownership Scope (`app.py:812-817`):** The SQL update query appends `AND {scope_sql}` where `player_scope(g.user)` injects `teamName = ?` binding the manager's assigned team (`g.user['teamName']`). If the player belongs to another team, `cur.rowcount == 0` and the server raises HTTP 403 Forbidden: `'Forbidden: you can only manage players of your own team'`.
- **Can a manager call any other admin-style endpoint?** **NO.** Every other administrative endpoint (`/api/admin/*`, `/api/teams` POST/PUT/DELETE, `/api/teams/<name>/flag`, `/api/players/<pid>/assignment`, `/api/series` POST/PUT/DELETE, `/api/seed`) is guarded with `@access('admin')`, which strictly rejects manager tokens with HTTP 403 Forbidden.
**Evidence:** `app.py:792-820`, `rbac.py:48-52`.
**Status:** VERIFIED
**Notes:** None.

---

### Q38
**Answer:** 
- **Can an admin manage fan accounts (revoke, reinstate, delete, change role)?** **NO.** There is no endpoint in `app.py` and no control in `admin.html` to list, view, revoke, reinstate, or delete fan accounts.
- **Is there any endpoint or UI to change a user's role or team?** **NO.** 
  - User role is assigned permanently at creation (`'fan'` in `POST /api/register`, `'manager'` in `POST /api/register/manager`).
  - Team assignment for a manager is permanently locked to the invitation's `teamName`.
  - No `PUT /api/users/<id>` or role-change API exists anywhere in the codebase.
**Evidence:** Code search across `app.py` and `admin.html` confirms zero endpoints or UI controls for fan account moderation or user role mutation.
**Status:** VERIFIED
**Notes:** None.

---

### Q39
**Answer:** 
**NO.** A manager cannot access another team's draft squad via the API.
This is enforced in two places:
1. **Manager Private Draft Endpoint (`app.py:1223-1232`):** `GET /api/series/<series_id>/squad/own` queries `SeriesTeams` strictly against `g.user['teamName']`. A manager cannot pass a rival team name to this route.
2. **Read-only Squad Viewer Endpoint (`app.py:1273-1300`):** `GET /api/series/<series_id>/teams/<team_name>/squad` invokes `can_view_squad(g.user, canonical_team, sub_status)`:
```python
def can_view_squad(actor, team_name, status):
    if status == 'final':
        return True
    if not actor:
        return False
    if actor['role'] == 'admin':
        return True
    if actor['role'] == 'manager' and (actor.get('teamName') or '').strip().lower() == team_name.strip().lower():
        return True
    return False
```
If a rival manager or fan attempts to view a team whose status is `pending` or `draft`, `can_view_squad` returns `False`, causing the endpoint to return an empty squad list:
```json
{
  "message": "Squad is private while in draft state.",
  "series": { ... },
  "team": { ... },
  "squad": [],
  "squadStatus": "draft"
}
```
**Evidence:** `rbac.py:30-46`, `app.py:1273-1300`.
**Status:** VERIFIED
**Notes:** None.

---

### Q40
**Answer:** 
Differences between Guest and Logged-in Fan:
1. **Public vs App Navigation Bar (`navbar.js:102-124, 139-190`):**
   - **Guest:** Navbar renders `data-variant="public"` with anchor links (`Home`, `About`, `What's Inside`, `How It Works`), plus action buttons: `"Login"` (linking to `login.html`) and `"Register Now"` (linking to `signup.html`).
   - **Logged-in Fan:** Navbar renders `data-variant="app"` with internal links (`Dashboard`, `Players`, `Teams`, `Series`), user avatar chip displaying the fan's initials/image, full name, role badge (`"Fan"`), and a `"Sign Out"` button.
2. **Access to App Shell Pages (`shell.js:43`):**
   - If a Guest attempts to open `index.html` (Dashboard), `shell.js` detects `!getUser()` and immediately redirects the browser to `landing.html`.
   - A logged-in Fan is permitted on `index.html`, `players.html`, `teams.html`, `series.html`, and `profile.html`.
3. **Buttons & Actions across Pages:**
   - On `teams.html`: Guest cannot see or click "Add Team". (Fan also cannot; only Admin can).
   - On `players.html`: Guest cannot see or click "Add Player". (Fan also cannot; only Admin/Manager can).
   - On `series.html`: Guest cannot see "Create Series" or "Select Squad" buttons. Fan can see "View Squad" for finalized squads.
   - On `profile.html`: Guest is redirected to `landing.html`; Fan can edit their full name, password, and upload an avatar.
**Evidence:** `navbar.js:70-190`, `shell.js:43`, `teams.js:50-70`, `players.js:45-65`, `series.js:240-270`.
**Status:** VERIFIED
**Notes:** None.

---

## SECTION 5: Squad drafting engine

### Q41
**Answer:** 
Exact squad rules, layer of enforcement, and failure errors:
1. **Minimum Squad Limit (11 players):**
   - **Backend (`app.py:948-949`):** `if final and len(ids) < 11: raise ApiError('A minimum of 11 players is required to finalize the squad', 400)`.
   - **Frontend JS (`series.js:5199-5204`):** `if (selectedIds.size < 11) { toast('A minimum of 11 players is required to finalize squad', 'error'); return; }`. Also updates footer status text: `"Pick at least 11 players to submit."`
   - **Database Trigger:** Not enforced by trigger (enforced at API application layer).
2. **Maximum Squad Limit (25 frontend / 30 backend):**
   - **Backend (`app.py:929-930`):** `if len(ids) > 30: raise ApiError('Too many players selected', 400)`.
   - **Frontend JS (`series.js:4731`):** `const isValid = (selected >= 11 && cntWk >= 1 && selected <= 25);` (disables submit button if > 25).
3. **Wicketkeeper Requirement (at least 1 keeper):**
   - **Backend:** **NOT ENFORCED.** The backend only validates total count and team ownership.
   - **Frontend JS (`series.js:5227-5251`):** Checks `selectedIds` against `r.includes('keep') || r.includes('wk')`. If absent: `toast('Squad must include at least one wicket-keeper', 'error');`. Also footer displays: `"Include at least one wicket-keeper."`
4. **Captain / Vice-Captain Rules:**
   - **Backend:** Passive database columns `isCaptain` and `isViceCaptain` exist in `SeriesSquadPlayers` (default 0).
   - **Frontend:** **NO UI CONTROLS EXIST.** Neither captain nor vice-captain selection is exposed or validated in `#squadSelectModal`.
5. **Team Roster Ownership:**
   - **Backend (`app.py:943-946`):** Validates all selected player IDs belong to the manager's team: `if owned != len(ids): raise ApiError('Squad contains players that are not in your team', 400)`.
**Evidence:** `app.py:927-952`, `series.js:4731, 5199-5251`.
**Status:** VERIFIED
**Notes:** Note the divergence between backend max (30) and frontend validation (25).

---

### Q42
**Answer:** 
- **Is saving a draft also validated, or only final submit?**
  Saving a draft (`PUT /api/series/<id>/squad/own`) validates:
  1. That the series exists (`Series not found`, 404).
  2. That the manager's team is enrolled in the series (`Your team is not part of this series`, 403).
  3. That the total player count does not exceed 30 (`Too many players selected`, 400).
  4. That every selected player ID belongs to the manager's team (`Squad contains players that are not in your team`, 400).
  5. That the squad has not already been finalized (`Squad has already been finalized and locked`, 409).
- **Minimum and Maximum allowed for a draft:**
  - **Minimum:** **0 players.** `ids` can be completely empty `[]` when saving a draft.
  - **Maximum:** **30 players** on backend (`len(ids) <= 30`), **25 players** in frontend modal.
  The minimum of 11 players and the wicketkeeper check are strictly bypassed during draft saves.
**Evidence:** `app.py:927-947`, `series.js:5260-5290`.
**Status:** VERIFIED
**Notes:** None.

---

### Q43
**Answer:** 
Full state machine of `SquadSubmission.status`:
1. **Initial State: `'pending'`**
   - **Trigger:** Created automatically when admin creates a series (`POST /api/series`, `app.py:1071`) or updates series participating teams (`PUT /api/series/<id>`, `app.py:1193`).
   - **Side Effects:** Writes `audit_log` (`SERIES_CREATE`) and `change_log` (`series:created`).
2. **State Transition: `'pending'` -> `'draft'` (or `'draft'` -> `'draft'`)**
   - **Trigger:** Manager calls `PUT /api/series/<id>/squad/own` (`app.py:1257-1263`).
   - **Permission:** Assigned team manager only.
   - **Side Effects:**
     - Deletes previous draft entries in `SeriesSquadPlayers` for that team and re-inserts current player IDs.
     - Inserts/updates `SquadSubmission` with `status = 'draft'`, `submittedBy = actor['id']`, `updated = datetime('now')`, `finalizedAt = NULL`.
     - Writes `change_log` with entity `'squads'`, entityKey `'<seriesID>:<teamName>'`, action `'draft'`, and `scopeTeam = teamName`.
     - Draft squad remains hidden from rivals and fans.
3. **State Transition: `'pending'` / `'draft'` -> `'final'`**
   - **Trigger:** Manager calls `POST /api/series/<id>/squad/own/submit` (`app.py:1265-1271`).
   - **Permission:** Assigned team manager only.
   - **Side Effects:**
     - Validates `len(ids) >= 11`.
     - Replaces rows in `SeriesSquadPlayers`.
     - Updates `SquadSubmission` with `status = 'final'`, `finalizedAt = datetime('now')`.
     - Writes `change_log` with entity `'squads'`, entityKey `'<seriesID>:<teamName>'`, action `'final'`, and `scopeTeam = NULL` (publicly visible).
     - Renders squad immediately visible to all roles and fans in `GET /api/series/<id>/teams/<team>/squad`.
     - Locks squad permanently.
4. **Terminal / Immutable:** No transitions out of `'final'` exist.
**Evidence:** `app.py:927-975`, `app.py:1257-1271`.
**Status:** VERIFIED
**Notes:** None.

---

### Q44
**Answer:** 
- **Does any code exist to unlock a final squad?** **NO.**
  Searching all files for `unlock` yields exactly 1 occurrence across the entire codebase: line 55 of `landing.html` in public marketing copy (`"Unlock full team potential with rich analytics"`). There is zero code or API route to unlock a locked squad.
- **Does any code enforce a deadline or date?** **NO.**
  - `deadline`: 0 occurrences across all `.py`, `.js`, `.html` files.
  - `startDate`: 0 occurrences.
  - `endDate`: 0 occurrences.
  - `expires`: Occurs only in session token expiry and manager invitation expiry.
Squad lock is purely state-driven (`SquadSubmission.status = 'final'`), with no scheduled temporal deadlines.
**Evidence:** Grep across all codebase files for `unlock`, `deadline`, `startDate`, `endDate`.
**Status:** VERIFIED
**Notes:** None.

---

### Q45
**Answer:** 
- **Does any code let a manager set captain or vice-captain in the squad modal?** **NO.**
  The `#squadSelectModal` in `series.html` only renders selection checkboxes/pills for adding/removing players. There are no radio buttons, dropdowns, or toggles to assign captaincy.
- **Where are `isCaptain` and `isViceCaptain` used?**
  1. Defined as `INTEGER DEFAULT 0` columns in `SeriesSquadPlayers` table schema (`migrations.py:192-193`).
  2. Selected in SQL query in `view_series_squad_readonly` (`app.py:1304`): `SELECT ... ssp.isCaptain, ssp.isViceCaptain FROM SeriesSquadPlayers ssp ...`.
  3. Returned as passive boolean/integer properties in the squad JSON response.
  4. Never rendered or styled in `#squadViewModal`. They remain completely inert legacy schema attributes.
**Evidence:** `series.html:150-250`, `series.js:4600-4800, 6100-6250`, `app.py:1304`.
**Status:** VERIFIED
**Notes:** None.

---

### Q46
**Answer:** 
- **Squad Strength Formula:** **FAKE / PLACEHOLDER.**
  There is no algorithm, no batting rating, no bowling rating, and no weighted skill computation.
- **Exact Code:** In `series.js:6121-6126`:
  ```javascript
  const squadCount = squad.length;
  const totalEl = document.getElementById('sv-stat-total');
  if (totalEl) totalEl.textContent = squadCount;
  ```
  The element `#sv-stat-total` in `#squadViewModal` is simply bound directly to `squad.length`. If 15 players are selected, the squad metric displays `15`.
**Evidence:** `series.js:6121-6130`.
**Status:** VERIFIED
**Notes:** None.

---

### Q47
**Answer:** 
- **Role Count and Percentage Computation:**
  In `series.js:6134-6168`, roles are normalized via `normalizeRole(p.playerRole)` into four buckets: `WicketKeeper`, `Batsman`, `AllRounder`, `Bowler`.
  - Individual percentages are calculated using standard nearest-integer rounding: `Math.round((cnt / squadCount) * 100)`.
  - **Handling of totals that do not add to 100%:** Bowlers receive the remaining balance to guarantee the segmented bar totals exactly 100%:
    ```javascript
    const pWk = Math.round((cntWk / squadCount) * 100);
    const pBat = Math.round((cntBat / squadCount) * 100);
    const pAr = Math.round((cntAr / squadCount) * 100);
    const pBowl = Math.max(0, 100 - pWk - pBat - pAr);
    ```
- **Colors Used:**
  - WicketKeeper: `var(--lime, #b4ff2c)`
  - Batsman: `var(--sky, #6fd3ff)`
  - AllRounder: `var(--amber, #ffb84d)`
  - Bowler: `var(--rose, #ff8fa3)`
- **CSS Class Names:**
  - Status Badge: `.sv-squad-status-badge` (`.sv-badge-ok` or `.sv-badge-empty`).
  - Distribution Meter Bar: `.sv-distribution-meter` containing `#sv-seg-wk`, `#sv-seg-bat`, `#sv-seg-ar`, `#sv-seg-bowl`.
  - Role Cards: `.sv-role-card` (appends `.warn` if keepers < 1), `.sv-role-card-hd`, `.sv-role-indicator`, `.sv-role-name`, `.sv-role-right`, `.sv-role-pct`, `.sv-role-num`, `.sv-role-bar-track`, `.sv-role-bar-fill`.
**Evidence:** `series.js:5500-5515`, `series.js:6134-6205`, `app.css`.
**Status:** VERIFIED
**Notes:** None.

---

### Q48
**Answer:** 
- **Confirmation Dialog:** **YES.** Triggered via browser native `window.confirm()` in `series.js:5215-5225`.
- **Exact Text:**
  `"Finalize and submit tournament squad with {selectedIds.size} players for {teamName}?\n\nOnce finalized, this squad cannot be edited."`
- **Buttons:** Browser native confirmation dialog buttons: **OK** (proceeds with submission) and **Cancel** (aborts submission and re-enables submit button).
- **Atomic Transaction:** **YES.** The submission executes inside `with write_txn() as conn:` (`app.py:1269-1271`), which executes SQLite `BEGIN IMMEDIATE`, replaces all `SeriesSquadPlayers` rows, and upserts `SquadSubmission` with status `'final'` within a single commit.
**Evidence:** `series.js:5215-5225`, `app.py:950-975, 1265-1271`.
**Status:** VERIFIED
**Notes:** None.

---

### Q49
**Answer:** 
- **What a Fan or Guest sees for `pending` or `draft` squad:**
  When a team's squad status is `pending` or `draft`, a Fan or Guest opening `#squadViewModal` sees an empty squad view with message: `"Squad is private while in draft state."`.
- **Is a non-final squad visible publicly?** **NO.**
- **Code Enforcement:** Backend `app.py:1292-1299` explicitly filters private squads:
  ```python
  if not can_view_squad(g.user, canonical_team, sub_status):
      return jsonify({
          'series': dict(s_row),
          'team': dict(t_row),
          'squad': [],
          'squadStatus': sub_status,
          'message': 'Squad is private while in draft state.'
      })
  ```
  In frontend `series.js:6128-6132`, if `squadCount == 0`, status badge shows `"Not Selected"`, meter widths are set to `0%`, and the right panel displays the empty state message.
**Evidence:** `app.py:1292-1299`, `series.js:6128-6132, 6210-6235`.
**Status:** VERIFIED
**Notes:** None.

---
"""

with open(out_path, 'a', encoding='utf-8') as f:
    f.write(part2_content)

print("Part 2 written successfully.")
