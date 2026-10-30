# -*- coding: utf-8 -*-
"""
Generates Part 19: Operations, Limitations & Technical Debt
"""

content = r"""# PART 19: Operations, Limitations & Technical Debt

This part provides an operational runbook, evaluates inherent architectural constraints of the single-node desktop architecture, and provides a forensic audit of technical debt, orphaned code, and test pollution.

---

## 19.1 Operational Runbook

### 19.1.1 Application Startup Lifecycle (`Start_App.bat`)
The application is designed for zero-configuration local deployment via the Windows batch script `Start_App.bat` [VERIFIED: `Start_App.bat:1-20`].

```mermaid
sequenceDiagram
    autonumber
    actor Operator as System Operator / Student
    participant Batch as Start_App.bat
    participant Migr as migrations.py
    participant Media as media.py
    participant Flask as app.py (Port 5001)
    participant Browser as Web Browser (Default)

    Operator->>Batch: Double-clicks Start_App.bat
    Batch->>Flask: Executes python app.py
    activate Flask
    Flask->>Migr: execute_migrations()
    Migr->>Migr: Inspect schema_version (Target: v14)
    Migr-->>Flask: All 14 migrations verified / applied
    Flask->>Media: ensure_dirs()
    Media->>Media: Create images/uploads/{avatars,players,flags,branding}
    Flask->>Flask: Register 70 routes & enable WAL mode
    Flask->>Browser: Launches http://127.0.0.1:5001/index.html
    Flask->>Flask: app.run(port=5001, debug=True)
    deactivate Flask
    Note over Batch,Flask: If Flask terminates unexpectedly, batch loops and restarts
```

### 19.1.2 Database Backup Procedure
- **Mechanism:** Live, zero-downtime database backups are performed utilizing SQLite's Online Backup API (`sqlite3.Connection.backup()`).
- **Procedure:**
  ```python
  import sqlite3
  src = sqlite3.connect('cricket_stats.db')
  dst = sqlite3.connect('dossier_work/db_backup.sqlite')
  with dst:
      src.backup(dst, pages=100)
  dst.close()
  src.close()
  ```
- **Integrity Guarantee:** Captures a point-in-time consistent snapshot even while WAL writes are active, without interrupting active web requests or causing file locks.

---

## 19.2 Architectural Limitations

### 19.2.1 Single-Process Concurrency & GIL
- **Constraint:** The development runner (`app.run()`) operates in a single Python process bounded by the Global Interpreter Lock (GIL).
- **Impact:** CPU-intensive tasks (such as synchronous image re-encoding via Pillow) block the event loop for subsequent incoming HTTP requests. Under concurrent multi-user load, requests experience sequential queueing.

### 19.2.2 SQLite Concurrent Write Contention
- **Constraint:** SQLite permits multiple simultaneous readers in WAL mode, but allows only **one active writer** at any given instant.
- **Impact:** Write operations acquire an exclusive table lock via `BEGIN IMMEDIATE`. If multiple managers attempt to finalize squads simultaneously during high-frequency tournament cutoffs, transactions will wait up to the SQLite timeout (default 5.0 seconds). If exceeded, SQLite raises `sqlite3.OperationalError: database is locked` (HTTP 500).

### 19.2.3 Absence of Asynchronous Job Queue
- **Constraint:** The architecture contains no message broker (RabbitMQ, Redis) or worker process (Celery).
- **Impact:** All operations must complete synchronously within the HTTP request/response cycle. Operations requiring disk I/O, image processing, or database migration must execute inline.

### 19.2.4 Absence of External Mail Transport (SMTP)
- **Constraint:** The system has no configured outbound SMTP mailer (`smtplib` is not utilized).
- **Impact:**
  - Manager registration links cannot be emailed automatically; administrators must manually copy the generated link from the modal and transmit it out-of-band (Slack, WhatsApp, Email).
  - Public contact inquiries submitted via `POST /api/contact` are stored in `contact_messages` but trigger zero email notifications to administrators.
  - Automated password reset workflows cannot be implemented without adding an email delivery provider.

---

## 19.3 Technical Debt Catalog

Forensic analysis of the codebase and database revealed three primary categories of technical debt: dead frontend/backend code, test data pollution, and hardcoded client fallbacks.

### 19.3.1 Dead Code & Unreferenced Modules

| File / Component | Type | Location | Forensic Evidence of Dead Status | Recommended Remediation |
|---|---|---|---|---|
| `transitions.js` | Frontend Script | Workspace Root | Grep search confirmed zero `<script src="transitions.js">` tags across all 11 HTML pages. Unused page animation prototype. | Safely delete file. |
| `DataSync` Object | Frontend Module | `series.js`, `players.js` | Remnant of an abandoned real-time synchronization layer. Methods are empty stubs or never invoked. | Remove stub declarations. |
| `GET /api/events` | Backend Route | `app.py:1450` | Server-Sent Events (SSE) streaming endpoint. Zero client JS files open an `EventSource('/api/events')` connection. | Deprecate and remove route. |
| `GET /api/changes` | Backend Route | `app.py:1480` | Outbox change-log poll endpoint. No client script requests change tokens. | Deprecate and remove route. |
| `POST /api/events/ticket` | Backend Route | `app.py:1440` | Generates SSE connection ticket. Zero callers. | Deprecate and remove route. |
| `GET /api/auth/me` | Backend Route | `app.py:310` | Returns current user payload. Frontend exclusively calls `GET /api/auth/profile`. | Safely remove route. |
| `PUT /api/players/<id>/assignment` | Backend Route | `app.py:780` | Specialized team transfer endpoint. Admin panel exclusively uses standard `PUT /api/players/<id>`. | Safely remove route. |
| `GET /api/squads` | Backend Route | `app.py:1150` | Generic squad list endpoint. Frontend exclusively calls `/api/series/<sid>/squad`. | Safely remove route. |
| `POST /api/seed` | Backend Route | `app.py:1495` | Re-seeds database from code. Redundant with migration scripts. Exposes mutation vector if not restricted. | Restrict to non-production or remove. |
| `POST /api/dev/reset` | Backend Route | `app.py:1515` | Wipes test tables. Dangerous if accessible outside test runner. | Remove from production build. |

---

### 19.3.2 Database Test Data Pollution

The active database `cricket_stats.db` contains significant residual artifacts from automated test runs:

| Entity Table | Real Production Count | Polluted Test Count | Total In DB | Identifiers & Patterns of Test Artifacts |
|---|---|---|---|---|
| `users` | 6 (1 Admin, 4 Managers, 1 Fan) | **119** Test Users | **125** Users | 47 rows with `email LIKE 'attacker_%@example.com'`; 72 rows with `email LIKE 'fan_%@test.com'`. |
| `Series` | 28 Named Tournaments | **101** Test Series | **129** Series | 101 rows with `name LIKE 'pytest_series_%'`. |
| `Team` | 10 Official National Teams | **1** Test Artifact | **11** Teams | Team ID 11: `"South Africa"` with short code `"RSA"`, 0 players, no flag URL, created during testing. |
| `contact_messages` | 2 Genuine Test Messages | 12 Automated Submissions | 14 Messages | Automated messages with body `"automated load test payload"`. |

> **Operational Recommendation:** Prior to formal demonstration or examiner inspection, execute a cleanup script targeting `WHERE name LIKE 'pytest_%'` and `WHERE email LIKE '%@example.com'`.

---

### 19.3.3 Hardcoded Client Fallbacks
- **Location:** `teams.js:35-50`, `series.js:110-125`.
- **Issue:** In the event that `/api/teams` encounters a network error, frontend scripts contain a hardcoded fallback array of 10 static team objects (India, Pakistan, Australia, England, South Africa, New Zealand, West Indies, Sri Lanka, Bangladesh, Afghanistan).
- **Risk:** If an administrator creates a new custom team via the Admin Panel (e.g. "Ireland" or "Netherlands"), and a transient network hiccup occurs, the UI falls back to the hardcoded 10-team array, causing the custom team to temporarily disappear from the view.
"""

with open('dossier_work/part_19.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_19.md successfully, length:", len(content))
