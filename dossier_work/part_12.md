# PART 12: Business Rules and Calculations

---

## 12.1 Business Rules Catalogue (`RULE-xxx`)

Every operational invariant in the system is codified below, identifying its precise enforcement layer and technical rationale.

### RULE-001: Tournament Squad Size Constraints
- **Statement:** A tournament squad must consist of between 11 and 25 players upon final submission. Draft saves permit 0 to 25 players.
- **Enforcement Layers:**
  - *Browser Client (`series.js:5203`):* Blocks submit if `selected.size < 11` (Toast: `"A minimum of 11 players is required to finalize squad"`). Prevents selecting a 26th player (Toast: `"Squad limit reached (25 players maximum)"`).
  - *Server API (`app.py:1120`):* Blocks final submit if `len(ids) < 11` (`ApiError('A minimum of 11 players is required to finalize the squad', 400)`). Rejects `len(ids) > 30` with `ApiError('Too many players selected', 400)`.
  - *Database (`cricket_stats.db`):* No database trigger checks the size count; enforcement rests on API and UI.
- **Boundaries & Edge Cases:**
  - 10 players -> Rejection on submit (HTTP 400). Draft save permitted (HTTP 200).
  - 11 players -> Submission accepted (HTTP 200).
  - 25 players -> Submission accepted (HTTP 200).
  - 26 to 30 players -> Blocked in UI; accepted by server if sent directly via raw API call (GAP-002).
  - 31 players -> Rejected by server with HTTP 400.
- **Why It Exists:**
  - `Why (evidence)`: A cricket match requires 11 players on the field. International tournament rules permit reserves up to 25 players.
  - `Why (inferred)`: Prevents bloated squad hoarding and ensures every submitted squad is capable of fielding a complete team.
- **Related Test:** `tests/test_rbac_constraints.py::test_squad_validation_and_lock_guards`

---

### RULE-002: Mandatory Wicket-Keeper Constraint
- **Statement:** A finalized tournament squad must include at least one specialist wicket-keeper (`playerRole == 'WicketKeeper'`).
- **Enforcement Layers:**
  - *Browser Client (`series.js:5251`):* Evaluates `cntWk = squad.filter(p => normalizeRole(p.playerRole) === 'WicketKeeper').length`. If `cntWk < 1`, blocks submission and displays error toast: `"Squad must include at least one wicket-keeper"`. Also marks the Wicket-Keeper card with `.warn` styling.
  - *Server API (`app.py:save_squad`):* **NOT ENFORCED.** The server does not inspect player roles during squad submission.
  - *Database:* **NOT ENFORCED.**
- **Why It Exists:**
  - `Why (evidence)`: The Laws of Cricket (MCC Law 27) require one fielding member to act as designated wicket-keeper.
  - `Why (inferred)`: Ensures competitive squad validity before administrative sign-off.
- **Severity Note:** Documented as `[PARTIAL]` enforcement. Bypassing the browser allows submitting a squad with 0 wicket-keepers.

---

### RULE-003: Squad Contract Ownership Invariant
- **Statement:** A manager can only select players who are legally contracted to their own national team in the master `Players` table.
- **Enforcement Layers:**
  - *Browser Client (`series.js:4010`):* UI only displays players belonging to the manager's team (`GET /api/series/<id>/squad/own` returns team roster).
  - *Server API (`app.py:1115`):* Queries `SELECT COUNT(*) FROM Players WHERE teamName = ? AND playerID IN (...)`. If count does not match `len(ids)`, raises `ApiError('Squad contains players that are not in your team', 400)`.
  - *Database Trigger (`trg_squad_player_in_team`):*
    ```sql
    BEFORE INSERT ON SeriesSquadPlayers
    WHEN NOT EXISTS (SELECT 1 FROM Players WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE)
    BEGIN SELECT RAISE(ABORT, 'player does not belong to this team'); END;
    ```
- **Why It Exists:**
  - `Why (evidence)`: Prevents fraudulent athlete poaching or registering unauthorized athletes for rival teams.
- **Related Test:** `tests/test_rbac_constraints.py::test_squad_validation_and_lock_guards`

---

### RULE-004: Permanent Squad Immutability Lock
- **Statement:** Once a tournament squad is finalized, it is permanently locked and immutable. No additions, deletions, or modifications can ever occur.
- **Enforcement Layers:**
  - *Browser Client (`series.js:4237`):* Disables all player selection checkboxes; hides submit buttons; renders `"Squad Finalized (Locked)"`.
  - *Server API (`app.py:1125`):* Checks `SquadSubmission.status`. If `'final'`, raises `ApiError('Squad has already been finalized and locked', 409)`.
  - *Database Trigger (`trg_squad_not_locked`):*
    ```sql
    BEFORE INSERT ON SeriesSquadPlayers
    WHEN EXISTS (SELECT 1 FROM SquadSubmission WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE AND status = 'final')
    BEGIN SELECT RAISE(ABORT, 'squad is final and locked'); END;
    ```
- **Why It Exists:**
  - `Why (evidence)`: Tournaments require absolute finality once squads are locked. Prevents post-announcement roster manipulation.
  - `Why (inferred)`: Eliminates dispute resolution overhead for tournament organizers.
- **Related Test:** `tests/test_rbac_constraints.py::test_squad_validation_and_lock_guards`

---

### RULE-005: Squad State Transition Machine
- **Statement:** A tournament squad submission follows an irreversible linear state progression: `pending` -> `draft` -> `final`.

```mermaid
stateDiagram-v2
    [*] --> pending: Series Created (Admin adds team)
    pending --> draft: Manager saves partial squad (PUT squad/own)
    pending --> final: Manager submits >=11 squad directly (POST squad/own/submit)
    draft --> draft: Manager updates draft (PUT squad/own)
    draft --> final: Manager submits >=11 squad (POST squad/own/submit)
    final --> [*]: Permanently Locked (Immutable)
```

| Source State | Target State | Permitted Action | Triggering API Endpoint | Conditions & Constraints |
|---|---|---|---|---|
| `pending` | `draft` | Save Draft | `PUT /api/series/<id>/squad/own` | 0 to 25 players selected |
| `pending` | `final` | Finalize Squad | `POST /api/series/<id>/squad/own/submit`| Minimum 11 players, >=1 WK (client) |
| `draft` | `draft` | Update Draft | `PUT /api/series/<id>/squad/own` | 0 to 25 players selected |
| `draft` | `final` | Finalize Squad | `POST /api/series/<id>/squad/own/submit`| Minimum 11 players, >=1 WK (client) |
| `final` | ANY | **ILLEGAL** | Any | Aborts with HTTP 409 and SQLite trigger exception |

---

### RULE-006: Exactly One Active Manager per Team
- **Statement:** A national cricket team may have at most one active manager account at any point in time.
- **Enforcement Layers:**
  - *Database:* Partial unique index `uq_one_active_manager_per_team ON users(teamName) WHERE role = 'manager' AND status = 'active'`.
  - *Server API (`app.py:328`):* `invite_manager()` checks `SELECT 1 FROM users WHERE teamName = ? AND role = 'manager' AND status = 'active'`. If exists, raises `ApiError('Team "..." already has an active manager', 409)`.
- **Why It Exists:**
  - `Why (evidence)`: Eliminates conflicting squad submissions from rival accounts claiming the same national team.
- **Related Test:** `tests/test_rbac_constraints.py::test_one_active_manager_and_one_open_invite_per_team`

---

### RULE-007: Exactly One Open Invitation per Team
- **Statement:** A national cricket team may have at most one unexpired, unrevoked manager invitation token outstanding.
- **Enforcement Layers:**
  - *Database:* Partial unique index `uq_one_open_invite_per_team ON invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL`.
  - *Server API (`app.py:335`):* Checks existing open invitations. If an expired invitation exists for that team, the server **automatically revokes the stale invitation** (`UPDATE invitations SET revokedAt = datetime('now') WHERE teamName = ? AND expiresAt < datetime('now')`) before permitting the new invitation [VERIFIED: `test_stale_expired_invitation_auto_revoked`].
- **Why It Exists:** Prevents token confusion and dangling manager onboarding links.

---

### RULE-008: Manager Invitation Lifetime & Single-Use Redemption
- **Statement:** Manager invitation tokens are valid for exactly 72 hours (3 days) from issuance and can be redeemed exactly once.
- **Enforcement Layers:**
  - *Expiration Bound:* Set to `datetime('now', '+3 days')` upon creation.
  - *Single-Use Atomic Update:*
    ```sql
    UPDATE invitations SET usedAt = datetime('now'), usedBy = ?
    WHERE id = ? AND usedAt IS NULL AND revokedAt IS NULL AND expiresAt > datetime('now');
    ```
    If `rowcount == 0`, raises `ApiError('Invalid or expired invitation token', 409)`.
- **Why It Exists:** Prevents token replay attacks and limits exposure window for unused credentials.

---

### RULE-009: Session Token Sliding Expiration
- **Statement:** Authenticated bearer tokens expire 7 days after creation. If accessed after more than 1 hour since `lastSeen`, the token's expiration date slides forward by 7 days.
- **Enforcement Layers:**
  - *Server API (`rbac.py:75`):*
    ```python
    if now - last_seen > 3600:
        new_exp = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
        conn.execute("UPDATE sessions SET lastSeen = datetime('now'), expiresAt = ? WHERE tokenHash = ?",
                     (new_exp, token_hash))
    ```
- **Why It Exists:** Active users remain logged in seamlessly without abrupt session drops, while abandoned sessions terminate after 7 days of inactivity.

---

### RULE-010: Manager Revocation Session Termination
- **Statement:** Revoking a manager instantly invalidates all their active login sessions.
- **Enforcement Layers:**
  - *Server API (`app.py:440`):*
    ```python
    conn.execute("UPDATE users SET status = 'revoked' WHERE id = ?", (manager_id,))
    conn.execute("DELETE FROM sessions WHERE userID = ?", (manager_id,))
    ```
- **Why It Exists:** Guarantees that a suspended manager cannot make subsequent API calls using a pre-existing token.
- **Related Test:** `tests/test_rbac_constraints.py::test_manager_revocation_kills_session`

---

### RULE-011: Player Deletion Lock on Finalized Squads
- **Statement:** A player cannot be deleted if they are part of a finalized tournament squad.
- **Enforcement Layers:**
  - *Server API (`app.py:868`):*
    ```python
    locked = conn.execute("""
        SELECT 1 FROM SeriesSquadPlayers ssp
        JOIN SquadSubmission sub ON ssp.seriesID = sub.seriesID AND ssp.teamName = sub.teamName COLLATE NOCASE
        WHERE ssp.playerID = ? AND sub.status = 'final'
    """, (pid,)).fetchone()
    if locked:
        raise ApiError('Cannot delete player who is part of a finalized series squad', 409)
    ```
- **Why It Exists:** Prevents historical records of tournament squads from having missing player foreign keys.

---

### RULE-012: Team Deletion Pre-Flight Blockers
- **Statement:** A national team cannot be deleted if it participates in a series, has players assigned, has a manager account, or has pending invitations.
- **Enforcement Layers:**
  - *Server API (`app.py:612`):* Executes 4 sequential blocker queries. Aborts with HTTP 409 on the first violation.
- **Why It Exists:** Protects relational consistency and prevents catastrophic cascade deletion of active tournament rosters.

---

### RULE-013: Tournament Minimum Team Requirement
- **Statement:** A tournament or series must enroll at least two distinct registered national cricket teams.
- **Enforcement Layers:**
  - *Server API (`app.py:1005`):* Checks `isinstance(teams, list)` and `len(set(clean_teams)) >= 2`. Verifies every team exists in `Team` table. Raises `ApiError('A series requires at least 2 distinct participating teams', 400)`.
- **Why It Exists:** A bilateral match or tournament cannot exist with fewer than two competitors.

---

## 12.2 Calculations, Formulas & Design Tokens

### 1. Squad Mix Segmented Distribution Formulas (`series.js:6149`)
```text
Total Squad Count: S = count(WicketKeeper) + count(Batsman) + count(AllRounder) + count(Bowler)

If S > 0:
  Percentage Wicket-Keepers:  P_wk   = Math.round((count(WicketKeeper) / S) * 100)
  Percentage Batters:          P_bat  = Math.round((count(Batsman) / S) * 100)
  Percentage All-Rounders:     P_ar   = Math.round((count(AllRounder) / S) * 100)
  Percentage Bowlers:          P_bowl = Math.max(0, 100 - (P_wk + P_bat + P_ar))   <-- Remainder Math
Else:
  All percentages = 0%
```
*Purpose:* The bowler segment takes the remainder so that the four meter segments **always sum to exactly 100%**, preventing visual meter overflows or gaps.

### 2. Role Hexadecimal Colors (`app.css:7210-7335`)
- **Batsman:** `#B7FF2A` (Lime green) | Background: `rgba(183, 255, 42, 0.15)` | Border: `rgba(183, 255, 42, 0.5)`
- **Bowler:** `#F87171` (Rose red) | Background: `rgba(239, 68, 68, 0.15)` | Border: `rgba(239, 68, 68, 0.5)`
- **All-Rounder:** `#38BDF8` (Sky blue) | Background: `rgba(56, 189, 248, 0.15)` | Border: `rgba(56, 189, 248, 0.5)`
- **Wicket-Keeper:** `#C084FC` (Purple) | Background: `rgba(168, 85, 247, 0.15)` | Border: `rgba(168, 85, 247, 0.5)`

### 3. Image Processing Constraints (`media.py:8-35`)
- Maximum Upload File Size: `3 * 1024 * 1024` bytes (3 MB).
- Allowed Formats: `.png`, `.jpg`, `.jpeg`, `.webp`. SVGs are strictly blocked.
- Resizing Bounds:
  - `avatar`: Max 512 x 512 px (LANCZOS).
  - `player`: Max 600 x 800 px (LANCZOS).
  - `flag`: Max 400 x 300 px (LANCZOS).
  - `branding`: Max 512 x 512 px (LANCZOS).
