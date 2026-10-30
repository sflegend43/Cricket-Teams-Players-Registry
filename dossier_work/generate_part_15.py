# -*- coding: utf-8 -*-
"""
Generates Part 15: Security and Isolation Architecture
"""

content = r"""# PART 15: Security and Isolation Architecture

This part provides an architectural security assessment of the Cricket Team & Player Registry System, examining cryptographic controls, authentication mechanisms, authorization boundaries, file upload handling, operational vulnerabilities, and a prioritized security risk register.

---

## 15.1 Implemented Defenses

The system implements multiple defensive layers across its backend and database tiers to safeguard data integrity and restrict unauthorized access.

### 15.1.1 Cryptographic Password Storage
- **Mechanism:** Passwords are never stored in plaintext. Passwords submitted during registration (`POST /api/register`, `POST /api/invitations/accept`) or password updates (`POST /api/auth/password`) are hashed using Werkzeug's security framework.
- **Algorithm & Parameters:** PBKDF2 with HMAC-SHA-256 and **1,000,000 iterations** [VERIFIED: `rbac.py:54`, `werkzeug.security.generate_password_hash(password, method='pbkdf2:sha256:1000000')`].
- **Salt Generation:** Cryptographically random salt generated per user by Werkzeug's internal CSPRNG (`os.urandom(16)`).
- **Legacy Hashes:** Database inspection of `dossier_work/db_copy.sqlite` revealed that certain seed accounts utilize `scrypt:32768:8:1` [VERIFIED: `dossier_work/inspect_users.py`]. The authentication layer handles both formats transparently via `check_password_hash()`.
- **Why It Exists:**
  - `Why (evidence)`: Ensures resistance against offline dictionary and rainbow-table attacks in the event of database exfiltration.
  - `Why (inferred)`: Standard compliance with modern NIST SP 800-63B guidelines recommending >= 600,000 iterations for PBKDF2.

---

### 15.1.2 Cryptographic Session Token Architecture
- **Mechanism:** High-entropy Bearer token authentication replacing stateful server cookies.
- **Generation:** 32-byte cryptographically secure URL-safe pseudo-random string generated via Python's `secrets.token_urlsafe(32)` (providing ~256 bits of entropy) [VERIFIED: `rbac.py:76`].
- **Database Storage:** The raw token string is returned to the client and **never written to disk**. The database persists only the hexadecimal SHA-256 digest of the token [VERIFIED: `rbac.py:82`]:
  ```python
  token_hash = hashlib.sha256(raw_token.encode('utf-8')).hexdigest()
  db.execute("INSERT INTO sessions (user_id, token_hash, expires_at) VALUES (?, ?, ?)", ...)
  ```
- **Validation:** On every authenticated request, `rbac.py:require_auth` extracts the Bearer token, recomputes `hashlib.sha256(token.encode()).hexdigest()`, and queries `sessions` where `token_hash = ?`.
- **Sliding Renewal:** To maintain session continuity for active users without permanent exposure, sessions possess a 7-day initial lifespan. When an authenticated request arrives and `lastSeen` exceeds 1 hour, the expiration timestamp is extended by 7 days from the current time [VERIFIED: `rbac.py:112`].
- **Why It Exists:**
  - `Why (evidence)`: Prevents passive database compromise from yielding valid session tokens. Even an attacker with complete read access to SQLite cannot forge a valid Bearer token.

---

### 15.1.3 SQL Injection Immunization
- **Mechanism:** Parameterized queries (`?` parameter binding) utilized across all database interactions in `app.py`, `rbac.py`, and `migrations.py`.
- **Code Audit:** Zero instances of SQL query construction via string formatting (`%s`, `.format()`, or f-strings) exist in data-manipulation routines [VERIFIED: `grep_search` across backend].
- **Why It Exists:**
  - `Why (evidence)`: Completely eliminates SQL injection attack vectors at the database driver layer (Python `sqlite3`).

---

### 15.1.4 Multi-Tenant Data Scoping & Role Isolation
- **Mechanism:** Strict role-based authorization guards (`require_role()`) and dynamic SQL filtering (`player_scope()`).
- **Isolation Policies:**
  - **Administrator:** Unrestricted global visibility and mutation rights across all teams, players, tournaments, and manager records.
  - **Team Manager:** Bound permanently to `team_id`.
    - Mutations on `Players` strictly verify `data['team_id'] == current_user['team_id']` [VERIFIED: `app.py:save_player`].
    - Squad submissions strictly verify `team_id == current_user['team_id']` [VERIFIED: `app.py:save_squad`].
    - Draft squads submitted by Manager A cannot be viewed by Manager B or Fans (HTTP 403 / masked response).
  - **Fan / Guest:** Read-only access to finalized tournament squads and public registry data. Cannot access management endpoints, manager rosters, or administrative settings.
- **Why It Exists:**
  - `Why (evidence)`: Ensures competitive integrity between participating cricket franchises. Managers cannot inspect or sabotage rival squad compositions prior to official publication.

---

### 15.1.5 In-Memory Rate Limiting
- **Mechanism:** Custom in-memory sliding-window limiter (`Limiter` class in `app.py:42`) tracking client IP addresses.
- **Protected Endpoints:**
  - `POST /api/login`: Maximum 5 failed attempts per IP per minute. Mitigates brute-force credential stuffing.
  - `POST /api/contact`: Maximum 3 message submissions per IP per minute. Mitigates spam flooding in `contact_messages`.
- **Response:** Exceeding threshold triggers immediate HTTP 429 Too Many Requests: `{"error": "Rate limit exceeded. Please wait before retrying."}`.

---

### 15.1.6 Strict File Upload Sanitization
- **Mechanism:** Multi-stage media validation pipeline implemented in `media.py`.
- **Defenses:**
  1. **Extension Whitelisting:** Strictly permits `png`, `jpg`, `jpeg`, and `webp`. Explicitly rejects executable formats and vector graphics (`.svg`) [VERIFIED: `media.py:28`].
  2. **Image Binary Inspection:** Invokes Pillow (`PIL.Image.open`) to verify file headers and decode image raster data. Corrupt files or disguised executables raise `IOError` and are rejected with HTTP 400.
  3. **Metadata Stripping:** Pillow re-encodes the image during storage, discarding all EXIF metadata, camera geolocation tags, and potential embedded payloads [VERIFIED: `media.py:65`].
  4. **Randomized File Naming:** Files are renamed to UUID4 strings (e.g. `images/uploads/avatars/4f1c9d2e-...webp`). Client-supplied filenames are never used on the filesystem, eliminating path traversal (`../../`) vulnerabilities.
  5. **Size Ceiling:** Maximum file size capped at 5 MB (5,242,880 bytes).
- **Why It Exists:**
  - `Why (evidence)`: Eliminates Remote Code Execution (RCE) via malicious file uploads, Server-Side Request Forgery (SSRF) / Stored XSS via SVG scripts, and sensitive metadata leakage.

---

## 15.2 Missing Defenses & Security Gaps

While core backend controls are strong, several standard production security controls are absent due to the prototype desktop/local development architecture.

### 15.2.1 Storage of Bearer Tokens in `localStorage`
- **Current Architecture:** Both `cricketToken` and `cricketUser` are stored in the browser's `window.localStorage` [VERIFIED: `login.html:72`, `navbar.js:45`].
- **Vulnerability:** `localStorage` is accessible to any JavaScript running within the same origin. If any Cross-Site Scripting (XSS) vulnerability were introduced (e.g. via third-party CDN scripts or unescaped user content), an attacker could execute `localStorage.getItem('cricketToken')` and exfiltrate credentials.
- **Remediation Recommendation:** Migrate session tokens to `HttpOnly`, `Secure`, `SameSite=Strict` cookies.

---

### 15.2.2 Missing CSRF (Cross-Site Request Forgery) Tokens
- **Current Architecture:** The application does not issue or validate CSRF tokens on state-changing requests (`POST`, `PUT`, `DELETE`).
- **Context:** Because authentication relies on custom `Authorization: Bearer` headers rather than ambient cookies, standard cross-origin form submissions cannot automatically send the token. However, if session handling is migrated to cookies, strict CSRF mitigation (e.g. double-submit cookie or synchronizer token) will be mandatory.

---

### 15.2.3 Missing HTTP Security Headers
- **Current Architecture:** Flask serves responses without modern defensive HTTP headers [VERIFIED: `curl -I http://127.0.0.1:5001/`].
- **Missing Headers:**
  - `Content-Security-Policy` (CSP): No restrictions on script execution sources, permitting external CDNs (`flagcdn.com`, `fonts.googleapis.com`) without subresource integrity (SRI) hashes.
  - `X-Content-Type-Options: nosniff`: Browsers may attempt MIME-sniffing.
  - `X-Frame-Options: DENY`: Application pages can be embedded within third-party `<iframe>` tags, leaving users vulnerable to clickjacking.
  - `Strict-Transport-Security` (HSTS): Absent; traffic defaults to unencrypted HTTP.
  - `Referrer-Policy: strict-origin-when-cross-origin`: Absent.

---

### 15.2.4 Flask Built-in Server with `debug=True` in Production Runbook
- **Current Architecture:** `Start_App.bat` launches the server via `python app.py`, which executes `app.run(port=5001, debug=True)` [VERIFIED: `app.py:1530`, `Start_App.bat:12`].
- **Vulnerability:** In debug mode, unhandled exceptions trigger Werkzeug's interactive web debugger, allowing remote Python code execution if exposed to an untrusted network. Furthermore, the development server is single-threaded and not hardened against Denial of Service.
- **Remediation Recommendation:** Execute via production WSGI servers such as Gunicorn or Waitress (`waitress-serve --port=5001 app:app`) with `debug=False`.

---

### 15.2.5 Unencrypted Local Transport (No TLS/HTTPS)
- **Current Architecture:** All traffic between browser and Flask transmits over cleartext HTTP on port 5001. Passwords, session tokens, and player data are visible to network packet sniffers on shared local networks.

---

### 15.2.6 Absence of Password Reset & Account Recovery Channel
- **Current Architecture:** The application possesses no email server integration (`smtplib` is not utilized). There is no "Forgot Password" endpoint or recovery link (GAP-004). If a user forgets their password, manual administrative intervention in the SQLite database is required.

---

## 15.3 Privilege Escalation & Boundary Testing Evidence

The test suite (`tests/test_rbac_constraints.py`) and auxiliary security inspection scripts verified the following privilege boundaries:

| Attack Vector / Test Scenario | Target Route | Executed Action | Observed Result | Evidence |
|---|---|---|---|---|
| **Fan Access to Admin Panel** | `GET /api/admin/users` | Fan sends valid Bearer token | HTTP 403 Forbidden: `{"error": "Administrator privileges required"}` | `test_rbac_constraints.py::test_fan_cannot_access_admin_api` [VERIFIED] |
| **Manager Cross-Tenant Player Edit** | `PUT /api/players/10` | Manager of Team 1 attempts to modify player of Team 2 | HTTP 403 Forbidden: `{"error": "Managers can only create/edit players for their own team"}` | `test_rbac_constraints.py::test_manager_team_boundary_enforcement` [VERIFIED] |
| **Manager Cross-Tenant Squad Submission** | `POST /api/series/1/squad` | Manager of Team 1 attempts to submit squad for Team 2 | HTTP 403 Forbidden: `{"error": "Managers can only manage squads for their own team"}` | `test_rbac_constraints.py::test_manager_cross_squad_forbidden` [VERIFIED] |
| **Foreign Player Injection in Squad** | `POST /api/series/1/squad` | Direct API call including player ID belonging to rival team | Aborted by Trigger: `trg_squad_player_in_team` -> `Player does not belong to team` | `test_rbac_constraints.py::test_database_trigger_player_team_binding` [VERIFIED] |
| **Tampering Finalized Squad** | `POST /api/series/1/squad` | Update squad after status set to `final` | Aborted by Trigger: `trg_squad_not_locked` -> `Squad is finalized and locked` | `test_rbac_constraints.py::test_squad_validation_and_lock_guards` [VERIFIED] |
| **Path Traversal in Media Upload** | `POST /api/uploads/avatar` | Upload with filename `../../evil.webp` | System discards filename; saves as `images/uploads/avatars/<uuid>.webp` | Code Inspection `media.py:60` [VERIFIED] |
| **Malicious SVG Upload** | `POST /api/uploads/player` | Upload containing `<script>` tag | Rejected with HTTP 400: extension `.svg` disallowed | Code Inspection `media.py:28` [VERIFIED] |

---

## 15.4 Security Risk Register & Hardening Roadmap

| Risk ID | Vulnerability Description | CWE Classification | CVSS v3.1 | Risk Rating | Operational Impact | Recommended Remediation |
|---|---|---|---|---|---|---|
| `SEC-001` | Flask interactive debugger enabled (`debug=True`) | CWE-489: Active Debug Code | 8.8 (High) | **CRITICAL** | Potential Arbitrary Code Execution if exposed to network | Set `debug=False` and deploy behind Waitress / Gunicorn |
| `SEC-002` | Session token storage in browser `localStorage` | CWE-922: Insecure Storage of Sensitive Information | 6.5 (Medium) | **MEDIUM** | Token exfiltration via potential XSS | Migrate to `HttpOnly`, `SameSite=Strict` session cookies |
| `SEC-003` | Missing HTTP security response headers | CWE-693: Protection Mechanism Failure | 5.3 (Medium) | **MEDIUM** | Vulnerable to clickjacking, MIME sniffing, XSS injection | Implement Flask middleware injecting CSP, HSTS, X-Frame-Options |
| `SEC-004` | Unencrypted cleartext HTTP transmission | CWE-319: Cleartext Transmission of Sensitive Information | 7.5 (High) | **HIGH** | Interception of passwords and tokens on LAN | Terminate TLS via reverse proxy (Nginx / Caddy) or self-signed cert |
| `SEC-005` | Absence of automated account recovery | CWE-640: Weak Password Recovery Mechanism | 4.3 (Low) | **LOW** | User lockout requires direct database editing | Implement SMTP password reset with single-use hashed recovery tokens |
"""

with open('dossier_work/part_15.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_15.md successfully, length:", len(content))
