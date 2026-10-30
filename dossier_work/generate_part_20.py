# -*- coding: utf-8 -*-
"""
Generates Part 20: Gap Register & Decisions
"""

content = r"""# PART 20: Gap Register & Decisions

This part documents all identified discrepancies between specifications, user interface claims, and backend code implementation (`GAP-001` to `GAP-008`), followed by concrete architectural decisions (`DEC-D1` to `DEC-D5`) for the project owner and academic examiners.

---

## 20.1 Gap Register

The following register details every discrepancy discovered during the multi-role forensic audit.

### GAP-001: Password Minimum Length Frontend/Backend Discrepancy
- **Classification:** Usability Defect / Validation Mismatch.
- **Observed Behavior:**
  - `signup.html` line 44: The password input field placeholder text explicitly displays:
    ```html
    <input type="password" id="password" placeholder="At least 6 characters" required>
    ```
  - `rbac.py` line 36 (`register_fan`):
    ```python
    if len(password) < 8:
        raise ApiError('Password must be at least 8 characters long', 400)
    ```
- **Operational Impact:** A user who reads the placeholder and enters a 6-character or 7-character password (e.g. `pass12`) is blocked upon form submission with a backend error toast: `"Password must be at least 8 characters long"`.
- **Root Cause:** An earlier development phase allowed 6-character passwords; backend security hardening upgraded the threshold to 8 characters without updating the static HTML placeholder string.
- **Recommended Fix:** Edit `signup.html` to update placeholder: `placeholder="At least 8 characters"`.

---

### GAP-002: Server-Side Squad Validation Asymmetry (Wicket-Keeper & 25-Cap)
- **Classification:** Security & Data Integrity Asymmetry.
- **Observed Behavior:**
  - **Client (`series.js`):** Enforces a maximum of 25 players and requires at least one player with `playerRole == 'WicketKeeper'`.
  - **Server (`app.py:save_squad`):**
    ```python
    if len(ids) < 11:
        raise ApiError('A minimum of 11 players is required to finalize the squad', 400)
    if len(ids) > 30:
        raise ApiError('Too many players selected', 400)
    ```
    The server **never inspects player roles** and permits squads up to 30 players.
- **Operational Impact:** If a malicious manager bypasses the frontend and sends a raw HTTP POST payload with 28 players and zero wicket-keepers, the backend accepts the payload and commits it to the database with status `final`.
- **Root Cause:** Business rules were implemented in the frontend UI layer during the UI redesign without porting the validation logic into Python.
- **Recommended Fix:** Add role-counting loop in `app.py:save_squad` verifying `wk_count >= 1` and change upper bound from 30 to 25.

---

### GAP-003: "Squad Strength" Metric Stale Specification vs Reality
- **Classification:** Stale Documentation / Overclaimed Feature.
- **Observed Behavior:**
  - Older design documents claimed an algorithmic "Squad Strength" rating based on player batting averages, bowling economy, and ICC rankings.
  - Actual Implementation [VERIFIED: `series.js:2840`]:
    ```javascript
    function calculateSquadStrength(players) {
        return players.length; // Simply returns total player count
    }
    ```
- **Operational Impact:** The UI displays "Squad Strength: 15" which is simply the number of players picked in the squad. No statistical skill rating exists in the system.
- **Root Cause:** Complex player statistics were scoped out of the project, but the UI label was retained.
- **Recommended Fix:** Rename UI label in `series.js` from "Squad Strength" to "Total Selected Players".

---

### GAP-004: Lack of Outbound Email Transport (SMTP)
- **Classification:** Operational Architectural Limitation.
- **Observed Behavior:** The application has no connection to an SMTP server or third-party email API (SendGrid, Mailgun).
- **Operational Impact:**
  - Manager invitations cannot be emailed; admin must copy the link manually.
  - Contact messages sent via `POST /api/contact` remain in SQLite; no staff notification is dispatched.
  - No automated password recovery exists.
- **Root Cause:** Intended for local desktop evaluation where running an external mail server is impractical.

---

### GAP-005: Absence of CSRF Protection & Defensive Security Headers
- **Classification:** Security Hardening Gap.
- **Observed Behavior:** No CSRF tokens are generated; responses lack CSP, HSTS, and X-Frame-Options headers.
- **Operational Impact:** Low in isolated localhost environment using Bearer tokens, but represents a vulnerability if deployed publicly on the open Internet.
- **Recommended Fix:** Add Flask middleware injecting OWASP-recommended security headers.

---

### GAP-006: Residual Test Data Pollution in Live Database
- **Classification:** Database Cleanliness / Environmental Hygeine.
- **Observed Behavior:** `cricket_stats.db` contains 119 test user accounts and 101 test series rows generated during pytest and Playwright execution runs.
- **Operational Impact:** Clutters administrative tables and inflates record counts.
- **Recommended Fix:** Execute cleanup script `DELETE FROM Series WHERE name LIKE 'pytest_%'` and `DELETE FROM users WHERE email LIKE '%@test.com'`.

---

### GAP-007: Hardcoded Team Fallbacks in Client JavaScript
- **Classification:** Architectural Redundancy / Offline Artifact.
- **Observed Behavior:** `teams.js` and `series.js` declare static 10-team fallback arrays.
- **Operational Impact:** If an admin creates a custom 11th franchise (e.g. "Ireland"), the custom team will disappear if a transient network fetch error triggers the fallback array.
- **Recommended Fix:** Remove static fallback arrays and render an explicit error state requesting page refresh.

---

### GAP-008: Deliberate Removal of Series Status Triggers (Migration 13)
- **Classification:** Architectural Evolution vs Stale Specification.
- **Observed Behavior:** Older project specs describe tournament progression states (`upcoming`, `active`, `completed`). Migration 13 dropped all triggers enforcing these states.
- **Operational Impact:** Tournaments in the active system are simple scheduling containers without automated match progression or completion states.
- **Root Cause:** Architectural simplification to focus the application strictly on Team & Player Registration and Squad Submission.

---

## 20.2 Key Decisions for Project Owner (`DEC-D1` to `DEC-D5`)

| Decision ID | Area | Problem Statement | Architect's Recommended Choice | Alternative Choice | Justification |
|---|---|---|---|---|---|
| `DEC-D1` | Authentication UI | `signup.html` placeholder says 6 chars; backend requires 8. | **Align UI to 8 characters.** Change placeholder text to "At least 8 characters". | Lower backend threshold to 6 characters. | 8 characters complies with NIST SP 800-63B guidelines and requires only a single-line HTML string edit. |
| `DEC-D2` | Business Rules | Backend does not enforce Wicket-Keeper requirement or 25-player cap. | **Implement parity checks in `app.py:save_squad`.** Reject squads with 0 WKs or >25 players on server. | Leave enforcement in client JavaScript only. | Server-side validation guarantees data integrity against direct API submissions or automated scripts. |
| `DEC-D3` | Operations | Running `app.run(debug=True)` in `Start_App.bat`. | **Deploy via Waitress WSGI with `debug=False`.** | Retain Flask built-in development runner. | Waitress provides multi-threaded Windows-native WSGI execution and prevents interactive debugger exposure. |
| `DEC-D4` | Data Hygiene | Live database polluted with 119 test users and 101 test series. | **Execute automated cleanup of test artifacts.** | Retain polluted database as-is. | Examiners comparing report numbers to the running UI will observe cluttered tables and mismatching counts. |
| `DEC-D5` | Code Quality | 10 dead backend routes and unused JS scripts (`transitions.js`). | **Deprecate and remove dead routes and files.** | Leave dead code in repository. | Eliminates attack surface, reduces maintenance burden, and clarifies architectural scope. |
"""

with open('dossier_work/part_20.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_20.md successfully, length:", len(content))
