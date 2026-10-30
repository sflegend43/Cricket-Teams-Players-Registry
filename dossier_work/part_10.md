# PART 10: CRUD Matrix and Change Propagation

---

## 10.1 Domain Entity CRUD Matrix

| Domain Entity | Operation | Initiating Page | Trigger Element | Handler Function | Endpoint & Method | Required Role | Side Effects (`audit_log` / `change_log`) | Error Handling & Rollback |
|---|---|---|---|---|---|---|---|---|
| **Team** | Create | `teams.html` | `#save-team-btn` | `teams.js:addTeam` | `POST /api/teams` | Admin | `audit: TEAM_CREATE`<br>`change: teams/created` | Rollback on unique duplicate (409) or bad input (400) |
| **Team** | Read | `teams.html`, `index.html` | Page load / filter | `loadTeams` | `GET /api/teams` | Authenticated | None | Displays error state & "Try again" button |
| **Team** | Update | `teams.html` | `#update-team-btn` | `saveEditTeam` | `PUT /api/teams/<name>` | Admin | `audit: TEAM_UPDATE`<br>`change: teams/updated` | Rollback on 404; retains original on crash |
| **Team** | Delete | `teams.html` | `#confirm-del-team`| `confirmDelete` | `DELETE /api/teams/<name>` | Admin | `audit: TEAM_DELETE`<br>`change: teams/deleted` | 4 Pre-flight blockers abort with 409 before delete |
| **Team Flag**| Upload | `teams.html` | `#team-flag-file` | `teams.js` | `POST /api/teams/<name>/flag`| Admin | `audit: TEAM_FLAG_UPDATE`<br>`change: teams/updated` | Rejects non-image with 400; leaves existing flag |
| **Player** | Create | `players.html`, `roster.html` | `#add-save-btn` | `players.js:addPlayer` | `POST /api/players` | Mgr (Own), Admin | `audit: None`<br>`change: players/created` | Rollback on bad role/missing team (400/404) |
| **Player** | Read | `players.html`, `roster.html` | Page load / filter | `loadPlayers` | `GET /api/players` | Authenticated | None | Displays empty state if no players match |
| **Player** | Update | `players.html` | `#edit-save-btn` | `savePlayer` | `PUT /api/players/<pid>` | Mgr (Own), Admin | `audit: None`<br>`change: players/updated` | SQL tenant scoping (`player_scope`) rejects rival update (403) |
| **Player** | Delete | `players.html` | `#confirm-del-btn` | `deletePlayer` | `DELETE /api/players/<pid>`| Mgr (Own), Admin | `audit: None`<br>`change: players/deleted` | Rejects with 409 if player in finalized squad |
| **Portrait** | Upload | `players.html` | `#edit-portrait-file`| `players.js` | `POST /api/players/<pid>/portrait`| Mgr (Own), Admin| `audit: PLAYER_PORTRAIT`<br>`change: players/updated` | Validates with Pillow; rejects SVG / >3MB with 400 |
| **Series** | Create | `series.html` | `#series-submit-btn`| `series.js:create` | `POST /api/series` | Admin | `audit: SERIES_CREATE`<br>`change: series/created` | Rollback if <2 teams or invalid team name (400/404) |
| **Series** | Read | `series.html`, `index.html` | Page load | `loadSeries` | `GET /api/series` | Authenticated | None | Displays "No tournaments scheduled" if empty |
| **Series** | Update | `series.html` | `#series-submit-btn`| `series.js:update` | `PUT /api/series/<id>` | Admin | `audit: SERIES_UPDATE`<br>`change: series/updated` | Rollback on 404; keeps original state |
| **Series** | Delete | `series.html` | `#btn-confirm-delete`| `series.js:delete` | `DELETE /api/series/<id>` | Admin | `audit: SERIES_DELETE`<br>`change: series/deleted` | Cascades delete through teams & squads |
| **Squad** | Save Draft | `series.html` | `#ss-btn-draft` | `saveSquadDraft` | `PUT /api/series/<id>/squad/own`| Manager (Own) | `audit: None`<br>`change: squads/draft` | Rejects with 409 if already finalized |
| **Squad** | Finalize | `series.html` | `#ss-btn-submit` | `submitFinalSquad`| `POST /api/series/<id>/squad/own/submit`| Manager (Own)| `audit: SQUAD_FINALIZE`<br>`change: squads/final` | Rejects with 400 if <11 players; 409 if already final |
| **Squad** | Read | `series.html` | `button[data-a="view"]`| `openSquadViewModal`| `GET /api/series/<id>/teams/<t>/squad`| Authenticated | None | Hides draft squads from rivals & fans via `can_view_squad` |
| **Invitation**| Issue | `admin.html` | `#btn-send-invite` | `admin.js:invite` | `POST /api/admin/managers/invite`| Admin | `audit: MANAGER_INVITE`<br>`change: invitation/invited`| 409 if team has active manager or open invite |
| **Invitation**| Revoke | `admin.html` | `.btn-revoke-invite`| `admin.js:revoke` | `DELETE /api/admin/invitations/<id>`| Admin | `audit: INVITE_REVOKE`<br>`change: invitation/invite_revoked`| 409 if token already redeemed |
| **Manager** | Revoke | `admin.html` | `.btn-revoke-mgr` | `admin.js:revokeMgr`| `POST /api/admin/managers/<id>/revoke`| Admin | `audit: MANAGER_REVOKE`<br>`change: managers/revoked`| Instantly deletes all sessions for manager |
| **Manager** | Reinstate | `admin.html` | `.btn-reinstate-mgr`| `admin.js:reinstate`| `POST /api/admin/managers/<id>/reinstate`| Admin | `audit: MANAGER_REINSTATE`<br>`change: managers/reinstated`| Sets manager status to 'active' |
| **Manager** | Delete | `admin.html` | `.btn-del-mgr` | `admin.js:delMgr` | `DELETE /api/admin/managers/<id>`| Admin | `audit: MANAGER_DELETE`<br>`change: managers/deleted`| Sets `SquadSubmission.submittedBy = NULL` before delete |
| **Settings**| Update | `admin.html` | `#btn-save-branding`| `admin.js:saveBrand`| `PUT /api/admin/settings` | Admin | `audit: SETTINGS_UPDATE`<br>`change: settings/updated`| Updates site name in `app_settings` |
| **Profile** | Update | `profile.html` | `#prof-save-btn` | `profile.js` | `PUT /api/me` | Authenticated | `audit: PROFILE_UPDATE`<br>`change: users/updated` | Rejects forbidden fields with 400; rolls back on 409 |

---

## 10.2 Change Propagation & Stale-Data Analysis

### How Mutations Reach Other Pages
1. **Intra-Page Updates:** Handled immediately via DOM manipulation. When a user creates a team or updates a player, the active JavaScript client updates its in-memory cache and re-renders the DOM view without reloading the entire page.
2. **Cross-Page Updates:** **Strictly Page-Reload / Re-fetch.**
   - When a manager updates a player portrait on `players.html`, an open `roster.html` page in another tab or browser **does not automatically update**.
   - The user on `roster.html` must navigate back, refresh the page (`F5`), or trigger a re-fetch to observe the updated portrait.
3. **Absence of Real-Time Push to Active UI:**
   - **No WebSockets exist.**
   - **No BroadcastChannel API exists.**
   - **No Client SSE Listeners:** Although `app.py` exposes a Server-Sent Events endpoint (`GET /api/events`) and a polling outbox endpoint (`GET /api/changes`), **neither is called or listened to by any active frontend JavaScript module**. They are dead backend mechanisms [VERIFIED: Part 0 Conflict 18].
4. **Stale Data Risks & Mitigations:**
   - *Risk:* A manager drafting a squad in Tab A while an Administrator deletes an enrolled team in Tab B.
   - *Mitigation:* The backend's `write_txn` and foreign keys stop illegal mutations. If the team was deleted, the manager's submission fails with HTTP 403 (`Your team is not part of this series`).
   - *Risk:* Two managers attempting to claim the same invitation token simultaneously.
   - *Mitigation:* SQLite's atomic update `UPDATE invitations SET usedAt = ... WHERE id = ? AND usedAt IS NULL` guarantees exactly one redemption succeeds; the second request receives HTTP 409.

---

## 10.3 Concurrency Control & Database Locking

- **Engine Concurrency:** SQLite 3.50.4 configured in Write-Ahead Logging mode (`PRAGMA journal_mode = WAL`).
  - Readers never block writers.
  - Writers never block readers.
  - Exactly one writer transaction is active at any instant.
- **Transaction Locking Mechanism (`write_txn`):**
  ```python
  @contextmanager
  def write_txn():
      with get_db() as conn:
          conn.execute("BEGIN IMMEDIATE")
          try:
              yield conn
              conn.commit()
          except Exception:
              conn.rollback()
              raise
  ```
- **Why `BEGIN IMMEDIATE`?**
  In SQLite's default deferred transaction mode, two concurrent threads can both execute `BEGIN`, perform reads, and subsequently attempt to upgrade to a write lock simultaneously, causing an immediate `sqlite3.OperationalError: database is locked`. `BEGIN IMMEDIATE` acquires the write lock at the start of the transaction, ensuring that concurrent requests wait in a queue up to the configured `PRAGMA busy_timeout = 5000` ms.

---

## 10.4 Audit Logging vs Change Logging

The system maintains two distinct logging tables:

| Characteristic | `audit_log` Table | `change_log` Table |
|---|---|---|
| **Primary Purpose** | Security, administrative oversight, and forensic accountability. | Transactional outbox pattern intended for entity change replication. |
| **Scope of Actions** | Significant user mutations: logins, invites, revocations, team/series CRUD, squad locks. | All entity mutations: created, updated, deleted, draft, final. |
| **User Identity** | Records executing `userID` and client IP address (`request.remote_addr`). | Records `scopeTeam` and `scopeUserID` for tenant filtering. |
| **Foreign Keys** | **None.** Preserves rows forever even when users are deleted. | **None.** Standalone sequencing table. |
| **Frontend Visibility** | **Zero UI.** No page or route in the application displays audit logs. | **Zero UI.** Read only by tests and dead SSE stubs. |
| **Mutations Ignored** | Player create/update/delete (routine player edits write to `change_log` only). | Failed requests and read queries write to neither. |
