import sqlite3
import os
import shutil
import tempfile
import hashlib
import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def resolve_db_path():
    override = os.environ.get('DB_PATH')
    if override:
        return override
    src_db = os.path.join(BASE_DIR, 'cricket_stats.db')
    # Railway (or any host with a mounted disk): keep the database on the volume
    # so logins, registrations and edits survive restarts and redeploys.
    volume = os.environ.get('RAILWAY_VOLUME_MOUNT_PATH') or os.environ.get('DATA_DIR')
    if volume:
        os.makedirs(volume, exist_ok=True)
        vol_db = os.path.join(volume, 'cricket_stats.db')
        if not os.path.exists(vol_db) and os.path.exists(src_db):
            part = f"{vol_db}.{os.getpid()}.tmp"
            shutil.copy2(src_db, part)
            os.replace(part, vol_db)
        return vol_db
    if os.environ.get('VERCEL'):
        tmp_db = os.path.join(tempfile.gettempdir(), 'cricket_stats.db')
        if not os.path.exists(tmp_db) and os.path.exists(src_db):
            tmp_part = f"{tmp_db}.{os.getpid()}.tmp"
            shutil.copy2(src_db, tmp_part)
            os.chmod(tmp_part, 0o644)
            os.replace(tmp_part, tmp_db)
        return tmp_db
    return src_db

DB_PATH = resolve_db_path()

def get_db(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn

def apply_migrations(db_path=DB_PATH):
    conn = get_db(db_path)
    with conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS schema_version (
                version INTEGER PRIMARY KEY,
                applied_at TEXT DEFAULT (datetime('now'))
            )
        ''')
        row = conn.execute("SELECT MAX(version) as v FROM schema_version").fetchone()
        current_version = row['v'] if row and row['v'] is not None else 0

    print(f"Current schema version: {current_version}")

    # Migration 1: Users table rebuild to 3-role CHECK with manager team binding
    if current_version < 1:
        print("Running migration 1: RBAC users schema...")
        conn.execute("PRAGMA foreign_keys = OFF")
        with conn:
            # Check existing columns in users
            cols = [r['name'] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
            
            conn.execute('''
                CREATE TABLE users_new (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    fullname    TEXT NOT NULL,
                    email       TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password    TEXT NOT NULL,
                    role        TEXT NOT NULL DEFAULT 'fan' CHECK (role IN ('fan','manager','admin')),
                    teamName    TEXT REFERENCES Team(teamName),
                    status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','revoked')),
                    avatarPath  TEXT,
                    created     TEXT DEFAULT (datetime('now')),
                    lastLogin   TEXT,
                    createdBy   INTEGER REFERENCES users_new(id),
                    CHECK ((role = 'manager' AND teamName IS NOT NULL)
                        OR (role <> 'manager' AND teamName IS NULL))
                )
            ''')

            # Migrate data from users
            old_users = conn.execute("SELECT * FROM users").fetchall()
            for u in old_users:
                u_dict = dict(u)
                old_role = str(u_dict.get('role', 'fan')).strip().lower()
                managed_team = u_dict.get('managedTeam') or u_dict.get('teamName')
                
                if old_role in ['admin'] or u_dict.get('isAdmin') == 1:
                    new_role = 'admin'
                    team_name = None
                elif old_role in ['teammanager', 'manager']:
                    new_role = 'manager'
                    team_name = managed_team if managed_team else 'Pakistan' # fallback to existing team
                else:
                    new_role = 'fan'
                    team_name = None

                conn.execute('''
                    INSERT INTO users_new (id, fullname, email, password, role, teamName, status, avatarPath, created)
                    VALUES (?, ?, ?, ?, ?, ?, 'active', ?, COALESCE(?, datetime('now')))
                ''', (
                    u_dict.get('id'),
                    u_dict.get('fullname', 'User'),
                    u_dict.get('email', f"user_{u_dict.get('id')}@cricket.com"),
                    u_dict.get('password', ''),
                    new_role,
                    team_name,
                    u_dict.get('avatarPath'),
                    u_dict.get('created')
                ))

            conn.execute("DROP TABLE users")
            conn.execute("ALTER TABLE users_new RENAME TO users")
            
            # Partial unique index: exactly one active manager per team
            conn.execute('''
                CREATE UNIQUE INDEX IF NOT EXISTS uq_one_active_manager_per_team
                ON users(teamName) WHERE role = 'manager' AND status = 'active'
            ''')
            conn.execute("INSERT INTO schema_version (version) VALUES (1)")
        conn.execute("PRAGMA foreign_keys = ON")
        print("Migration 1 complete.")

    # Migration 2: Sessions table
    if current_version < 2:
        print("Running migration 2: sessions table...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    tokenHash TEXT PRIMARY KEY,
                    userID    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created   TEXT DEFAULT (datetime('now')),
                    lastSeen  TEXT DEFAULT (datetime('now')),
                    expiresAt TEXT NOT NULL,
                    userAgent TEXT
                )
            ''')
            conn.execute("CREATE INDEX IF NOT EXISTS ix_sessions_user ON sessions(userID)")
            conn.execute("INSERT INTO schema_version (version) VALUES (2)")
        print("Migration 2 complete.")

    # Migration 3: Invitations table
    if current_version < 3:
        print("Running migration 3: invitations table...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS invitations (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    tokenHash TEXT NOT NULL UNIQUE,
                    teamName  TEXT NOT NULL REFERENCES Team(teamName),
                    email     TEXT NOT NULL COLLATE NOCASE,
                    createdBy INTEGER NOT NULL REFERENCES users(id),
                    createdAt TEXT DEFAULT (datetime('now')),
                    expiresAt TEXT NOT NULL,
                    usedAt    TEXT,
                    usedBy    INTEGER REFERENCES users(id),
                    revokedAt TEXT
                )
            ''')
            conn.execute('''
                CREATE UNIQUE INDEX IF NOT EXISTS uq_one_open_invite_per_team
                ON invitations(teamName) WHERE usedAt IS NULL AND revokedAt IS NULL
            ''')
            conn.execute("INSERT INTO schema_version (version) VALUES (3)")
        print("Migration 3 complete.")

    # Migration 4: Branding settings table
    if current_version < 4:
        print("Running migration 4: app_settings table...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updatedBy INTEGER REFERENCES users(id),
                    updated TEXT DEFAULT (datetime('now'))
                )
            ''')
            conn.execute("INSERT OR IGNORE INTO app_settings (key, value) VALUES ('siteName', 'CricketStats Pro')")
            conn.execute("INSERT OR IGNORE INTO app_settings (key, value) VALUES ('logoPath', 'Neon Cricket Heroes Poster.png')")
            conn.execute("INSERT INTO schema_version (version) VALUES (4)")
        print("Migration 4 complete.")

    # Migration 5: Image columns
    if current_version < 5:
        print("Running migration 5: image columns...")
        with conn:
            try:
                conn.execute("ALTER TABLE Players ADD COLUMN portraitPath TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                conn.execute("ALTER TABLE Team ADD COLUMN flagPath TEXT")
            except sqlite3.OperationalError:
                pass
            conn.execute("INSERT INTO schema_version (version) VALUES (5)")
        print("Migration 5 complete.")

    # Migration 6: SquadSubmission workflow table
    if current_version < 6:
        print("Running migration 6: SquadSubmission workflow...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS SquadSubmission (
                    seriesID    INTEGER NOT NULL,
                    teamName    TEXT NOT NULL,
                    status      TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','draft','final')),
                    submittedBy INTEGER REFERENCES users(id),
                    updated     TEXT DEFAULT (datetime('now')),
                    finalizedAt TEXT,
                    PRIMARY KEY (seriesID, teamName),
                    FOREIGN KEY (seriesID) REFERENCES Series(seriesID) ON DELETE CASCADE,
                    FOREIGN KEY (teamName) REFERENCES Team(teamName) ON DELETE CASCADE
                )
            ''')

            # Backfill SquadSubmission for existing SeriesTeams
            st_rows = conn.execute("SELECT st.seriesID, st.teamName, s.status as seriesStatus FROM SeriesTeams st JOIN Series s ON st.seriesID = s.seriesID").fetchall()
            for r in st_rows:
                s_id = r['seriesID']
                t_name = r['teamName']
                s_status = str(r['seriesStatus']).strip().lower()
                
                # Check how many squad players are already registered
                count = conn.execute("SELECT COUNT(*) as c FROM SeriesSquadPlayers WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (s_id, t_name)).fetchone()['c']
                
                if s_status in ['running', 'finished'] or count >= 11:
                    sub_status = 'final'
                    fin_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                elif count > 0:
                    sub_status = 'draft'
                    fin_at = None
                else:
                    sub_status = 'pending'
                    fin_at = None

                conn.execute('''
                    INSERT OR IGNORE INTO SquadSubmission (seriesID, teamName, status, finalizedAt)
                    VALUES (?, ?, ?, ?)
                ''', (s_id, t_name, sub_status, fin_at))

            conn.execute("INSERT INTO schema_version (version) VALUES (6)")
        print("Migration 6 complete.")

    # Migration 7: Notifications inbox
    if current_version < 7:
        print("Running migration 7: notifications inbox...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS notifications (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    recipientID INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    senderID    INTEGER REFERENCES users(id),
                    type        TEXT NOT NULL CHECK (type IN ('squad_request','squad_reminder','series_update')),
                    title       TEXT NOT NULL,
                    body        TEXT NOT NULL,
                    seriesID    INTEGER REFERENCES Series(seriesID) ON DELETE CASCADE,
                    teamName    TEXT,
                    isRead      INTEGER NOT NULL DEFAULT 0,
                    created     TEXT DEFAULT (datetime('now')),
                    readAt      TEXT
                )
            ''')
            conn.execute('''
                CREATE UNIQUE INDEX IF NOT EXISTS uq_squad_request_once
                ON notifications(recipientID, seriesID) WHERE type = 'squad_request'
            ''')
            conn.execute('''
                CREATE INDEX IF NOT EXISTS ix_notif_inbox
                ON notifications(recipientID, isRead, created DESC)
            ''')
            conn.execute("INSERT INTO schema_version (version) VALUES (7)")
        print("Migration 7 complete.")

    # Migration 8: Change log (Outbox)
    if current_version < 8:
        print("Running migration 8: change_log outbox...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS change_log (
                    seq         INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity      TEXT NOT NULL,
                    entityKey   TEXT,
                    action      TEXT NOT NULL,
                    scopeTeam   TEXT,
                    scopeUserID INTEGER,
                    created     TEXT DEFAULT (datetime('now'))
                )
            ''')
            conn.execute("CREATE INDEX IF NOT EXISTS ix_change_log_seq ON change_log(seq)")
            conn.execute("INSERT INTO schema_version (version) VALUES (8)")
        print("Migration 8 complete.")

    # Migration 9: Audit log
    if current_version < 9:
        print("Running migration 9: audit_log table...")
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    userID    INTEGER,
                    action    TEXT NOT NULL,
                    target    TEXT,
                    detail    TEXT,
                    ip        TEXT,
                    created   TEXT DEFAULT (datetime('now'))
                )
            ''')
            conn.execute("CREATE INDEX IF NOT EXISTS ix_audit_log_created ON audit_log(created DESC)")
            conn.execute("INSERT INTO schema_version (version) VALUES (9)")
        print("Migration 9 complete.")

    # Migration 10: Series table vocabulary normalization & CHECK
    if current_version < 10:
        print("Running migration 10: Series vocabulary normalization...")
        with conn:
            conn.execute("UPDATE Series SET status = 'running' WHERE LOWER(status) IN ('running', 'ongoing', 'live')")
            conn.execute("UPDATE Series SET status = 'finished' WHERE LOWER(status) IN ('finished', 'completed', 'done', 'past')")
            conn.execute("UPDATE Series SET status = 'upcoming' WHERE LOWER(status) NOT IN ('running', 'finished')")
            conn.execute("INSERT INTO schema_version (version) VALUES (10)")
        print("Migration 10 complete.")

    # Migration 11: Canonical status lowercase, series status triggers, squad DB-level guards
    if current_version < 11:
        print("Running migration 11: series status triggers and squad DB guards...")
        with conn:
            conn.execute("UPDATE Series SET status = LOWER(status)")

            conn.execute('''
                CREATE TRIGGER IF NOT EXISTS trg_series_status_ins
                BEFORE INSERT ON Series
                WHEN NEW.status NOT IN ('upcoming','running','finished')
                BEGIN SELECT RAISE(ABORT,'invalid series status'); END;
            ''')

            conn.execute('''
                CREATE TRIGGER IF NOT EXISTS trg_series_status_upd
                BEFORE UPDATE OF status ON Series
                WHEN NEW.status NOT IN ('upcoming','running','finished')
                BEGIN SELECT RAISE(ABORT,'invalid series status'); END;
            ''')

            conn.execute('''
                CREATE TRIGGER IF NOT EXISTS trg_series_terminal
                BEFORE UPDATE OF status ON Series
                WHEN OLD.status = 'finished' AND NEW.status <> 'finished'
                BEGIN SELECT RAISE(ABORT,'finished series is terminal'); END;
            ''')

            conn.execute("DROP TRIGGER IF EXISTS trg_squad_player_in_team")
            conn.execute('''
                CREATE TRIGGER IF NOT EXISTS trg_squad_player_in_team
                BEFORE INSERT ON SeriesSquadPlayers
                WHEN NOT EXISTS (SELECT 1 FROM Players
                                 WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE)
                BEGIN SELECT RAISE(ABORT,'player does not belong to this team'); END;
            ''')

            conn.execute('''
                CREATE TRIGGER IF NOT EXISTS trg_squad_not_locked
                BEFORE INSERT ON SeriesSquadPlayers
                WHEN EXISTS (SELECT 1 FROM SquadSubmission
                             WHERE seriesID = NEW.seriesID AND teamName = NEW.teamName COLLATE NOCASE
                               AND status = 'final')
                BEGIN SELECT RAISE(ABORT,'squad is final and locked'); END;
            ''')

            conn.execute("INSERT INTO schema_version (version) VALUES (11)")
        print("Migration 11 complete.")

    # Migration 12: Remove matchesPlayed, runsScored, wicketsTaken from Players
    if current_version < 12:
        print("Running migration 12: dropping matchesPlayed, runsScored, wicketsTaken from Players...")
        with conn:
            cols = [r['name'] for r in conn.execute("PRAGMA table_info(Players)").fetchall()]
            if 'matchesPlayed' in cols:
                conn.execute("ALTER TABLE Players DROP COLUMN matchesPlayed")
            if 'runsScored' in cols:
                conn.execute("ALTER TABLE Players DROP COLUMN runsScored")
            if 'wicketsTaken' in cols:
                conn.execute("ALTER TABLE Players DROP COLUMN wicketsTaken")
            conn.execute("INSERT INTO schema_version (version) VALUES (12)")
        print("Migration 12 complete.")

    # Migration 13: Remove status, format, and season from Series table & drop status triggers
    if current_version < 13:
        print("Running migration 13: removing status, format, season from Series...")
        with conn:
            conn.execute("DROP TRIGGER IF EXISTS trg_series_status_ins")
            conn.execute("DROP TRIGGER IF EXISTS trg_series_status_upd")
            conn.execute("DROP TRIGGER IF EXISTS trg_series_terminal")
            cols = [r['name'] for r in conn.execute("PRAGMA table_info(Series)").fetchall()]
            if 'status' in cols:
                conn.execute("ALTER TABLE Series DROP COLUMN status")
            if 'format' in cols:
                conn.execute("ALTER TABLE Series DROP COLUMN format")
            if 'season' in cols:
                conn.execute("ALTER TABLE Series DROP COLUMN season")
            conn.execute("INSERT INTO schema_version (version) VALUES (13)")
        print("Migration 13 complete.")

    # Migration 14: Drop notifications table and clean notification change_log entries
    if current_version < 14:
        print("Running migration 14: dropping notifications table...")
        with conn:
            conn.execute("DROP TABLE IF EXISTS notifications")
            conn.execute("DELETE FROM change_log WHERE entity = 'notifications'")
            conn.execute("INSERT INTO schema_version (version) VALUES (14)")
        print("Migration 14 complete.")

    # Migration 15: Persisted team preference for fans (series ordering)
    if current_version < 15:
        print("Running migration 15: adding users.preferredTeam...")
        with conn:
            cols = [r['name'] for r in conn.execute('PRAGMA table_info(users)').fetchall()]
            if 'preferredTeam' not in cols:
                conn.execute('ALTER TABLE users ADD COLUMN preferredTeam TEXT')
            conn.execute("INSERT INTO schema_version (version) VALUES (15)")
        print("Migration 15 complete.")

    conn.close()
    print("All migrations executed successfully.")

if __name__ == '__main__':
    apply_migrations()
