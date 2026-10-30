# PART 22: Design Decision Log (`DEC-001` to `DEC-012`)

This part records the 12 primary architectural, security, database, and user interface design decisions made across the lifecycle of the Cricket Team & Player Registry System, documenting the problem context, the decision taken, technical justification, and consequences.

---

### DEC-001: Decoupled Static HTML / REST API Architecture vs Server-Side Jinja2
- **Context:** The application required a responsive, interactive user interface capable of dynamic filtering and zero-scroll modal interactions.
- **Decision:** Reject server-side Jinja2 template rendering entirely. Flask operates purely as a static file server (`send_from_directory`) and JSON micro-API provider; all UI rendering is performed client-side using vanilla JavaScript DOM APIs and `fetch()`.
- **Rationale:**
  - Eliminates server-side template compilation overhead, drastically reducing CPU cycles per request.
  - Decouples frontend development from Python backend execution.
  - Allows static assets to be cached aggressively by the browser.
- **Consequences:** Client JavaScript must manage authentication state in `localStorage` and handle dynamic DOM updates manually.

---

### DEC-002: Embedded SQLite 3 with WAL Mode vs External Database Server
- **Context:** The system is designed for local student demonstrations, portable evaluation, and single-institution deployments.
- **Decision:** Utilize embedded SQLite 3 with Write-Ahead Logging (`PRAGMA journal_mode = WAL;`) and synchronous normal mode (`PRAGMA synchronous = NORMAL;`).
- **Rationale:**
  - Zero external installation or configuration overhead (no MySQL/PostgreSQL daemon required).
  - Entire database resides in a single portable file (`cricket_stats.db`).
  - WAL mode permits concurrent readers without blocking active writers.
- **Consequences:** Limits write scalability to a single process; concurrent write spikes can encounter SQLite lock contention (`sqlite3.OperationalError: database is locked`).

---

### DEC-003: High-Entropy Bearer Token Architecture with SHA-256 Storage
- **Context:** User sessions require secure authentication across stateless REST API endpoints.
- **Decision:** Generate 32-byte URL-safe cryptographic tokens (`secrets.token_urlsafe(32)`). Return the raw token to the client, but store **only the SHA-256 digest** in the `sessions` table.
- **Rationale:**
  - Precludes session hijacking if the SQLite database file is exfiltrated or inspected. An attacker with full read access to `cricket_stats.db` cannot reverse the SHA-256 hash to authenticate as an admin or manager.
- **Consequences:** The server must re-hash the incoming Bearer token on every authenticated request before querying the database.

---

### DEC-004: Cryptographic Invitation System for Manager Onboarding
- **Context:** Team manager accounts must be securely bound to specific national franchises without allowing arbitrary public users to claim franchise management.
- **Decision:** Implement a two-tier onboarding system: Administrators issue cryptographic invitations with 3-day expiration tokens stored as SHA-256 hashes in `invitations`. Candidates complete registration via `register-manager.html?token=...`.
- **Rationale:**
  - Eliminates open manager registration vulnerabilities.
  - Guarantees franchise assignment at the database level before manager account creation.
- **Consequences:** System lacks automated email dispatch; administrators must transmit generated invitation links to candidates manually.

---

### DEC-005: Database Trigger Enforcement of Squad Immutability
- **Context:** Finalized tournament squads must be permanently locked against modifications, player replacements, or deletions.
- **Decision:** Enforce squad locking at the database engine layer via trigger `trg_squad_not_locked` rather than relying exclusively on API application code.
- **Rationale:**
  - Defense-in-depth: Even if a software bug, rogue API route, or administrative script attempts an unauthorized SQL update, SQLite aborts the transaction immediately with `RAISE(ABORT, 'Squad is finalized and locked')`.
- **Consequences:** Squad unlocking is impossible without direct schema modification or trigger dropping, preventing post-deadline adjustments.

---

### DEC-006: In-Database Multi-Tenant Isolation (`player_scope`)
- **Context:** Team managers must be strictly restricted to managing their own franchise roster without seeing or modifying rival draft data.
- **Decision:** Implement dynamic SQL query scoping (`player_scope`) inside `rbac.py` combined with explicit ownership checks in write endpoints.
- **Rationale:**
  - Prevents horizontal privilege escalation and accidental cross-tenant data leaks.
  - Ensures clean separation of concerns in the business logic tier.
- **Consequences:** Every endpoint interacting with players or squads must consistently invoke `player_scope()` or check `current_user['team_id']`.

---

### DEC-007: Image Upload Re-Encoding via Pillow with Metadata Stripping
- **Context:** User avatars, player portraits, and franchise flags can be uploaded by authenticated users, introducing risks of malicious file execution or EXIF privacy leakage.
- **Decision:** Pass all uploaded files through Pillow (`PIL.Image.open`), reject SVGs, strip EXIF metadata, re-encode as clean WebP/JPEG binaries, and save with randomized UUID4 filenames.
- **Rationale:**
  - Completely neutralizes Stored XSS via malicious SVG files.
  - Eliminates path traversal attacks by discarding client-supplied file names.
  - Removes sensitive camera and GPS metadata from player portraits.
- **Consequences:** Introduces synchronous CPU overhead during file uploads; requires Pillow dependency in `requirements.txt`.

---

### DEC-008: Zero-Scroll Split Modal Layout for Squad Selection
- **Context:** Managers evaluating squad balance must simultaneously inspect available roster players, live role counters, and submission controls without losing visual context.
- **Decision:** Design `#squadSelectModal` with a two-column split layout (`.squad-select-split`) engineered to fit completely within 1366×768 laptop viewports at 100% and 90% zoom without outer scrollbars.
- **Rationale:**
  - Drastically improves usability by keeping the live balance mix and finalize button continuously visible while scrolling the player list.
- **Consequences:** Requires rigid CSS flexbox height constraints and nested overflow containers (`.squad-select-roster`).

---

### DEC-009: Strict Cascade Deletion Locks on Franchises and Players
- **Context:** Deleting a team or player that is referenced in tournament series or finalized squads would cause dangling references and corrupt tournament archives.
- **Decision:** Implement strict pre-deletion dependency checks in `DELETE /api/teams/<id>` and `DELETE /api/players/<id>`, returning HTTP 400 if any dependent records exist.
- **Rationale:**
  - Protects tournament historical integrity. Prevents accidental deletion of active tournament participants.
- **Consequences:** Administrators must remove tournament assignments before deleting a team or player.

---

### DEC-010: Removal of Series Status Match Tracking (Migration 13)
- **Context:** Earlier prototypes attempted to include tournament match status progression (`upcoming -> active -> completed`), match scoring stubs, and complex triggers.
- **Decision:** Deliberately drop series status triggers in Migration 13 and simplify the `Series` table to serve purely as a tournament scheduling and squad submission container.
- **Rationale:**
  - Focuses the system strictly on its core mission: Team & Player Registry and Squad Management.
  - Removes non-functional match simulation stubs that could not be fully supported.
- **Consequences:** The system does not track match scores, tournament winners, or active/completed states.

---

### DEC-011: Vanilla JavaScript Architecture without Heavy Frontend Frameworks
- **Context:** Choice of frontend technology stack for educational transparency and operational simplicity.
- **Decision:** Build the entire frontend client using vanilla ECMAScript 6+ with standard Web APIs (DOM, `fetch`, `localStorage`).
- **Rationale:**
  - Zero build step (no Webpack, Vite, Babel, or npm compilation).
  - Instant source code auditability by academic examiners.
  - Zero third-party JavaScript bundle security vulnerabilities.
- **Consequences:** Requires manual state synchronization and explicit DOM manipulation routines across pages.

---

### DEC-012: In-Memory Sliding-Window Rate Limiting
- **Context:** Authentication and public contact endpoints are susceptible to brute-force credential guessing and spam flooding.
- **Decision:** Implement a lightweight in-memory rate limiter (`Limiter` in `app.py`) tracking client IP addresses.
- **Rationale:**
  - Protects against automated brute-force attacks without requiring external Redis or database storage.
- **Consequences:** Rate limiting state is volatile and resets if the Flask process restarts.
