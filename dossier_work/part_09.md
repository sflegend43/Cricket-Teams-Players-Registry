# PART 9: Data Model

---

## 9.1 Relational Entity Inventory & Exact DDL

The database contains exactly **15 application tables** plus internal SQLite metadata (`sqlite_sequence`). Database integrity is verified via `PRAGMA integrity_check` returning `ok` [VERIFIED: Part 0].

### 1. `Team` Table (11 Rows)
```sql
CREATE TABLE Team (
    teamName    TEXT PRIMARY KEY,
    country     TEXT NOT NULL,
    headCoach   TEXT,
    managerName TEXT,
    teamType    TEXT DEFAULT 'National',
    teamLogo    TEXT,
    countryLogo TEXT,
    flagPath    TEXT
);
```

### 2. `Players` Table (250 Rows)
```sql
CREATE TABLE Players (
    playerID          TEXT PRIMARY KEY,
    playerName        TEXT NOT NULL,
    playerDOB         TEXT,
    playerNationality TEXT,
    playerRole        TEXT NOT NULL CHECK (playerRole IN ('Batsman','Bowler','AllRounder','WicketKeeper')),
    teamName          TEXT REFERENCES Team(teamName) ON DELETE SET NULL,
    playerPic         TEXT,
    battingStyle      TEXT,
    bowlingStyle      TEXT,
    battingOrder      TEXT,
    battingPosition   TEXT,
    portraitPath      TEXT
);
```

### 3. `Series` Table (129 Rows)
```sql
CREATE TABLE Series (
    seriesID   INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesName TEXT NOT NULL,
    seriesType TEXT DEFAULT 'Tournament',
    teamsCount INTEGER DEFAULT 0
);
```

### 4. `SeriesTeams` Table (230 Rows)
```sql
CREATE TABLE SeriesTeams (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID   INTEGER NOT NULL REFERENCES Series(seriesID) ON DELETE CASCADE,
    teamName   TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
    UNIQUE(seriesID, teamName)
);
```

### 5. `SquadSubmission` Table (230 Rows)
```sql
CREATE TABLE SquadSubmission (
    seriesID    INTEGER NOT NULL REFERENCES Series(seriesID) ON DELETE CASCADE,
    teamName    TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
    status      TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','draft','final')),
    submittedBy INTEGER REFERENCES users(id) ON DELETE NO ACTION,
    updated     TEXT DEFAULT (datetime('now')),
    finalizedAt TEXT,
    PRIMARY KEY (seriesID, teamName)
);
```

### 6. `SeriesSquadPlayers` Table (497 Rows)
```sql
CREATE TABLE SeriesSquadPlayers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    seriesID      INTEGER NOT NULL REFERENCES Series(seriesID) ON DELETE CASCADE,
    teamName      TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
    playerID      TEXT NOT NULL REFERENCES Players(playerID) ON DELETE CASCADE,
    isCaptain     INTEGER DEFAULT 0,
    isViceCaptain INTEGER DEFAULT 0,
    UNIQUE(seriesID, teamName, playerID)
);
```

### 7. `Squad` Table (10 Rows)
```sql
CREATE TABLE Squad (
    squadID     INTEGER PRIMARY KEY AUTOINCREMENT,
    teamName    TEXT NOT NULL REFERENCES Team(teamName) ON DELETE CASCADE,
    squadName   TEXT NOT NULL,
    format      TEXT DEFAULT 'All-Format',
    playerCount INTEGER DEFAULT 0,
    UNIQUE(teamName, squadName)
);
```

### 8. `users` Table (125 Rows)
```sql
CREATE TABLE users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname    TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password    TEXT NOT NULL,
    role        TEXT NOT NULL DEFAULT 'fan' CHECK (role IN ('fan','manager','admin')),
    teamName    TEXT REFERENCES Team(teamName) ON DELETE NO ACTION,
    status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','revoked')),
    avatarPath  TEXT,
    created     TEXT DEFAULT (datetime('now')),
    lastLogin   TEXT,
    createdBy   INTEGER REFERENCES users(id) ON DELETE NO ACTION,
    CHECK ((role = 'manager' AND teamName IS NOT NULL) OR (role <> 'manager' AND teamName IS NULL))
);
```

### 9. `sessions` Table (612 Rows)
```sql
CREATE TABLE sessions (
    tokenHash TEXT PRIMARY KEY,
    userID    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created   TEXT DEFAULT (datetime('now')),
    lastSeen  TEXT DEFAULT (datetime('now')),
    expiresAt TEXT NOT NULL,
    userAgent TEXT
);
```

### 10. `invitations` Table (10 Rows)
```sql
CREATE TABLE invitations (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    tokenHash TEXT NOT NULL UNIQUE,
    teamName  TEXT NOT NULL REFERENCES Team(teamName) ON DELETE NO ACTION,
    email     TEXT NOT NULL COLLATE NOCASE,
    createdBy INTEGER NOT NULL REFERENCES users(id) ON DELETE NO ACTION,
    createdAt TEXT DEFAULT (datetime('now')),
    expiresAt TEXT NOT NULL,
    usedAt    TEXT,
    usedBy    INTEGER REFERENCES users(id) ON DELETE NO ACTION,
    revokedAt TEXT
);
```

### 11. `app_settings` Table (2 Rows)
```sql
CREATE TABLE app_settings (
    key       TEXT PRIMARY KEY,
    value     TEXT,
    updatedBy INTEGER REFERENCES users(id) ON DELETE NO ACTION,
    updated   TEXT DEFAULT (datetime('now'))
);
```

### 12. `audit_log` Table (1,734 Rows)
```sql
CREATE TABLE audit_log (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    userID  INTEGER,
    action  TEXT NOT NULL,
    target  TEXT,
    detail  TEXT,
    ip      TEXT,
    created TEXT DEFAULT (datetime('now'))
);
```

### 13. `change_log` Table (957 Rows)
```sql
CREATE TABLE change_log (
    seq         INTEGER PRIMARY KEY AUTOINCREMENT,
    entity      TEXT NOT NULL,
    entityKey   TEXT,
    action      TEXT NOT NULL,
    scopeTeam   TEXT,
    scopeUserID INTEGER,
    created     TEXT DEFAULT (datetime('now'))
);
```

### 14. `contact_messages` Table (3 Rows)
```sql
CREATE TABLE contact_messages (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL,
    email   TEXT NOT NULL,
    message TEXT NOT NULL,
    created TEXT DEFAULT (datetime('now'))
);
```

### 15. `schema_version` Table (14 Rows)
```sql
CREATE TABLE schema_version (
    version    INTEGER PRIMARY KEY,
    applied_at TEXT DEFAULT (datetime('now'))
);
```

---

## 9.2 Triggers and Named Indexes

### Active Database Triggers

#### 1. Contract Integrity Trigger: `trg_squad_player_in_team`
```sql
CREATE TRIGGER trg_squad_player_in_team
BEFORE INSERT ON SeriesSquadPlayers
WHEN NOT EXISTS (
    SELECT 1 FROM Players
    WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE
)
BEGIN
    SELECT RAISE(ABORT, 'player does not belong to this team');
END;
```
- **Target Table:** `SeriesSquadPlayers` (Before Insert)
- **Enforcement:** Verifies that a player being added to a series squad belongs to that team in the master `Players` table.
- **Why It Exists:** Enforces relational eligibility rules directly inside SQLite, preventing illegal squad hijacking even if raw SQL is executed.

#### 2. Immutability Lock Trigger: `trg_squad_not_locked`
```sql
CREATE TRIGGER trg_squad_not_locked
BEFORE INSERT ON SeriesSquadPlayers
WHEN EXISTS (
    SELECT 1 FROM SquadSubmission
    WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE
      AND status = 'final'
)
BEGIN
    SELECT RAISE(ABORT, 'squad is final and locked');
END;
```
- **Target Table:** `SeriesSquadPlayers` (Before Insert)
- **Enforcement:** Aborts insert if the team's squad submission record for that series has `status = 'final'`.
- **Why It Exists:** Guarantees permanent post-submission immutability.

### Named Performance & Partial Indexes

1. **`uq_one_active_manager_per_team`:**
   ```sql
   CREATE UNIQUE INDEX uq_one_active_manager_per_team
   ON users(teamName) WHERE role = 'manager' AND status = 'active';
   ```
   *Purpose:* Partial unique index enforcing that a team cannot have more than one active manager at a time.
2. **`uq_one_open_invite_per_team`:**
   ```sql
   CREATE UNIQUE INDEX uq_one_open_invite_per_team
   ON invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL;
   ```
   *Purpose:* Partial unique index preventing duplicate concurrent invitations for the same team.
3. **`ix_audit_log_created`:** `CREATE INDEX ix_audit_log_created ON audit_log(created DESC);`
4. **`ix_change_log_seq`:** `CREATE INDEX ix_change_log_seq ON change_log(seq);`
5. **`ix_sessions_user`:** `CREATE INDEX ix_sessions_user ON sessions(userID);`

---

## 9.3 Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    Team ||--o{ Players : "contracts"
    Team ||--o{ SeriesTeams : "enrolls"
    Team ||--o{ SquadSubmission : "submits"
    Team ||--o{ SeriesSquadPlayers : "fields"
    Team ||--o{ Squad : "maintains"
    Team ||--o| users : "managed_by"
    Team ||--o{ invitations : "receives"

    Series ||--o{ SeriesTeams : "contains"
    Series ||--o{ SquadSubmission : "governs"
    Series ||--o{ SeriesSquadPlayers : "includes"

    Players ||--o{ SeriesSquadPlayers : "selected_for"

    users ||--o{ sessions : "authenticates"
    users ||--o{ SquadSubmission : "finalized_by"
    users ||--o{ invitations : "issues"
    users ||--o{ app_settings : "configures"

    Team {
        TEXT teamName PK
        TEXT country
        TEXT headCoach
        TEXT managerName
        TEXT teamType
        TEXT flagPath
        TEXT teamLogo
    }

    Players {
        TEXT playerID PK
        TEXT playerName
        TEXT playerRole
        TEXT battingStyle
        TEXT bowlingStyle
        TEXT battingOrder
        TEXT battingPosition
        TEXT teamName FK
        TEXT portraitPath
    }

    Series {
        INTEGER seriesID PK
        TEXT seriesName
        TEXT seriesType
        INTEGER teamsCount
    }

    SeriesTeams {
        INTEGER id PK
        INTEGER seriesID FK
        TEXT teamName FK
    }

    SquadSubmission {
        INTEGER seriesID PK, FK
        TEXT teamName PK, FK
        TEXT status
        INTEGER submittedBy FK
        TEXT finalizedAt
    }

    SeriesSquadPlayers {
        INTEGER id PK
        INTEGER seriesID FK
        TEXT teamName FK
        TEXT playerID FK
    }

    users {
        INTEGER id PK
        TEXT fullname
        TEXT email UK
        TEXT password
        TEXT role
        TEXT teamName FK
        TEXT status
        TEXT avatarPath
    }

    sessions {
        TEXT tokenHash PK
        INTEGER userID FK
        TEXT expiresAt
        TEXT lastSeen
    }

    invitations {
        INTEGER id PK
        TEXT tokenHash UK
        TEXT teamName FK
        TEXT email
        TEXT expiresAt
        TEXT usedAt
        TEXT revokedAt
    }
```

---

## 9.4 Foreign Key Deletion Behavior Matrix

| Parent Table | Child Table | Foreign Key Column | Action on Parent `DELETE` | Architectural Rationale & Implementation Note |
|---|---|---|---|---|
| `Team` | `Players` | `Players.teamName` | `ON DELETE SET NULL` | If a team is deleted, contracted players become unassigned free agents instead of being erased. |
| `Team` | `SeriesTeams` | `SeriesTeams.teamName` | `ON DELETE CASCADE` | Purges tournament enrollment entries when team is removed. (Pre-flight blocker stops this). |
| `Team` | `SquadSubmission`| `SquadSubmission.teamName`| `ON DELETE CASCADE` | Purges squad submission state if team is removed. |
| `Team` | `SeriesSquadPlayers`| `SeriesSquadPlayers.teamName`| `ON DELETE CASCADE` | Purges squad player records if team is removed. |
| `Team` | `users` | `users.teamName` | `ON DELETE NO ACTION` | Application pre-flight blocker checks `users WHERE teamName=?` before deletion. |
| `Series` | `SeriesTeams` | `SeriesTeams.seriesID` | `ON DELETE CASCADE` | Deleting a tournament automatically purges its team enrollment records. |
| `Series` | `SquadSubmission`| `SquadSubmission.seriesID`| `ON DELETE CASCADE` | Deleting a tournament automatically purges its squad submissions. |
| `Series` | `SeriesSquadPlayers`| `SeriesSquadPlayers.seriesID`| `ON DELETE CASCADE` | Deleting a tournament automatically purges all squad player selections. |
| `Players` | `SeriesSquadPlayers`| `SeriesSquadPlayers.playerID`| `ON DELETE CASCADE` | Deleting a player removes them from tournament squads. Application blocks if squad is final. |
| `users` | `sessions` | `sessions.userID` | `ON DELETE CASCADE` | Deleting a user immediately purges all their active session tokens. |
| `users` | `SquadSubmission`| `SquadSubmission.submittedBy`| `ON DELETE NO ACTION` | Prior to deleting a manager, `delete_manager()` explicitly executes `UPDATE SquadSubmission SET submittedBy = NULL` to prevent foreign key errors [VERIFIED: `app.py:495`]. |
| `users` | `invitations` | `invitations.createdBy`| `ON DELETE NO ACTION` | Preserves audit record of who issued the token. |

---

## 9.5 Data Explicitly NOT Stored (Anti-Pattern Register)

The system intentionally omits the following data items:
1. **Career Batting & Bowling Metrics:** No career runs, balls faced, wickets taken, economy rates, strike rates, or career averages exist. Migration 12 dropped `matchesPlayed`, `runsScored`, `wicketsTaken` from `Players`.
2. **ICC Rankings & Team Standings:** No team ranking, player ranking, points, net run rate, or tournament table standings exist.
3. **Match Win / Loss Records:** No historical win/loss ratios, match results, or head-to-head records exist in `Team`.
4. **Tournament Schedule Dates:** No tournament start dates, finish dates, match venues, or calendar deadlines exist in `Series`.
5. **Captaincy Assignment:** Columns `isCaptain` and `isViceCaptain` exist in DDL for `SeriesSquadPlayers` but are completely ignored by the backend API and frontend UI.
6. **Notification Records:** The `notifications` table was dropped in Migration 14.

---

## 9.6 Real Data vs Test Data Distribution

```text
========================================================================================
TABLE                   TOTAL ROWS      REAL SEED ROWS      TEST ARTIFACTS     PERCENT REAL
========================================================================================
Players                 250             250                 0                  100.0%
Team                    11              10                  1                  90.9%
Squad                   10              10                  0                  100.0%
users                   125             6                   119                4.8%
Series                  129             28 (named series)   101 (test runs)    21.7%
SeriesTeams             230             56                  174                24.3%
SquadSubmission         230             56                  174                24.3%
SeriesSquadPlayers      497             140                 357                28.2%
invitations             10              5                   5                  50.0%
sessions                612             2                   610                0.3%
audit_log               1,734           25                  1,709              1.4%
change_log              957             30                  927                3.1%
contact_messages        3               3                   0                  100.0%
app_settings            2               2                   0                  100.0%
schema_version          14              14                  0                  100.0%
========================================================================================
```

- **The Real Seed Dataset:**
  - 10 National Cricket Boards: Afghanistan, Australia, Bangladesh, England, India, New Zealand, Pakistan, South Africa, Sri Lanka, West Indies.
  - Exactly 25 contracted players per team (250 players total).
  - 1 System Administrator account: `admin@cricket.com`.
  - 4 Initial Managers: Pakistan (`manager@pakistan.com`), England (`manager@england.com`), India (`manager@india.com`), Australia (`aus_mgr_...@aus.com`).
  - 1 Real Fan: `sflegend43@gmail.com`.
- **The Test Debris:**
  - 11th Team: `"South Africa"` (created as a disposable team during test runs; has 0 players).
  - 47 Attacker Accounts: Created during rate limit security testing (`attacker_...`).
  - 72 Automated Test Fans: Created during test suite runs (`fan_...`, `fan_s8_...`).
  - ~101 Duplicate Series: Iteratively generated during pytest runs ("Asia Champions Trophy 2026", "Trophy Section 8", "Transition Series", "Log Series").
