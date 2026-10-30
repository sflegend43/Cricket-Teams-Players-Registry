import sqlite3
import shutil
import json
import os

LIVE_DB = "cricket_stats.db"
COPY_DB = os.path.join("dossier_work", "db_copy.sqlite")

# Safely copy database
if os.path.exists(LIVE_DB):
    # Use SQLite online backup to ensure clean copy even if WAL is open
    src = sqlite3.connect(f"file:{LIVE_DB}?mode=ro", uri=True)
    dst = sqlite3.connect(COPY_DB)
    src.backup(dst)
    src.close()
    dst.close()
    print(f"Copied {LIVE_DB} to {COPY_DB} via SQLite backup API")
else:
    print(f"ERROR: {LIVE_DB} does not exist!")
    exit(1)

# Connect read-only to copy
uri = f"file:{os.path.abspath(COPY_DB)}?mode=ro"
conn = sqlite3.connect(uri, uri=True)
cursor = conn.cursor()

result = {}

# 1. Pragma integrity
cursor.execute("PRAGMA integrity_check")
result["integrity_check"] = cursor.fetchall()

# 2. Pragma user_version and foreign_keys
cursor.execute("PRAGMA user_version")
result["user_version"] = cursor.fetchone()[0]

cursor.execute("PRAGMA foreign_keys")
result["foreign_keys"] = cursor.fetchone()[0]

# 3. Master objects
cursor.execute("SELECT type, name, tbl_name, rootpage, sql FROM sqlite_master ORDER BY type, name")
result["sqlite_master"] = [
    {"type": row[0], "name": row[1], "tbl_name": row[2], "rootpage": row[3], "sql": row[4]}
    for row in cursor.fetchall()
]

# Get list of tables
tables = [m["name"] for m in result["sqlite_master"] if m["type"] == "table" and not m["name"].startswith("sqlite_")]
result["tables"] = tables

# 4. Table info, foreign keys, indexes, row counts for each table
table_details = {}
for t in tables:
    td = {}
    cursor.execute(f"PRAGMA table_info({t})")
    td["columns"] = [
        {"cid": r[0], "name": r[1], "type": r[2], "notnull": r[3], "dflt_value": r[4], "pk": r[5]}
        for r in cursor.fetchall()
    ]
    cursor.execute(f"PRAGMA foreign_key_list({t})")
    td["foreign_keys"] = [
        {"id": r[0], "seq": r[1], "table": r[2], "from": r[3], "to": r[4], "on_update": r[5], "on_delete": r[6], "match": r[7]}
        for r in cursor.fetchall()
    ]
    cursor.execute(f"PRAGMA index_list({t})")
    td["indexes"] = [
        {"seq": r[0], "name": r[1], "unique": r[2], "origin": r[3], "partial": r[4]}
        for r in cursor.fetchall()
    ]
    cursor.execute(f"SELECT COUNT(*) FROM {t}")
    td["row_count"] = cursor.fetchone()[0]
    table_details[t] = td
result["table_details"] = table_details

# 5. Schema version table (if exists)
if "schema_version" in tables:
    cursor.execute("SELECT * FROM schema_version ORDER BY version")
    result["schema_version_rows"] = cursor.fetchall()

# 6. Distinct values of enum columns across tables
enums = {}
enum_queries = [
    ("players", "playerRole"),
    ("players", "battingStyle"),
    ("players", "bowlingStyle"),
    ("players", "battingOrder"),
    ("players", "battingPosition"),
    ("series", "seriesType"),
    ("series", "status"),
    ("users", "role"),
    ("teams", "teamType"),
    ("squads", "status"),
    ("invitations", "status"),
    ("audit_log", "entity"),
    ("audit_log", "action"),
    ("change_log", "entity"),
    ("change_log", "action")
]

for tbl, col in enum_queries:
    if tbl in tables:
        # Check if column exists
        col_names = [c["name"] for c in table_details[tbl]["columns"]]
        if col in col_names:
            cursor.execute(f"SELECT DISTINCT {col}, COUNT(*) FROM {tbl} GROUP BY {col}")
            enums[f"{tbl}.{col}"] = cursor.fetchall()
        else:
            enums[f"{tbl}.{col}"] = f"[MISSING COLUMN {col} in {tbl}]"
result["enums"] = enums

# 7. Password hash algorithms in users
if "users" in tables:
    cursor.execute("SELECT password FROM users")
    hashes = cursor.fetchall()
    hash_types = {}
    for (p,) in hashes:
        prefix = p.split("$")[0] if "$" in p else "unknown_or_plain"
        hash_types[prefix] = hash_types.get(prefix, 0) + 1
    result["password_hash_distribution"] = hash_types

# 8. Real vs test data analysis
# Users:
if "users" in tables:
    user_cols = [c["name"] for c in table_details["users"]["columns"]]
    cursor.execute(f"SELECT * FROM users")
    all_users = cursor.fetchall()
    result["users_columns"] = user_cols
    # strip passwords for safety
    safe_users = []
    pwd_idx = user_cols.index("password") if "password" in user_cols else -1
    for u in all_users:
        u_list = list(u)
        if pwd_idx != -1:
            u_list[pwd_idx] = "[REDACTED_HASH]"
        safe_users.append(dict(zip(user_cols, u_list)))
    result["all_users_safe"] = safe_users
    result["total_users"] = len(all_users)

# Teams:
if "teams" in tables:
    cursor.execute("SELECT id, name, shortName FROM teams")
    teams_all = cursor.fetchall()
    result["teams"] = teams_all

# Series:
if "series" in tables:
    cursor.execute("SELECT id, name, seriesType, status FROM series")
    series_all = cursor.fetchall()
    result["total_series"] = len(series_all)
    # test series
    test_series = [s for s in series_all if any(k in s[1].lower() for k in ["test", "temp", "dummy", "sample"])]
    result["test_series_count"] = len(test_series)
    result["real_series"] = [s for s in series_all if not any(k in s[1].lower() for k in ["test", "temp", "dummy"])]

# Players:
if "players" in tables:
    cursor.execute("SELECT COUNT(*) FROM players")
    result["total_players"] = cursor.fetchone()[0]

# Squads:
if "squads" in tables:
    cursor.execute("SELECT * FROM squads")
    result["squads_rows"] = cursor.fetchall()

# Squad players:
if "squad_players" in tables:
    cursor.execute("SELECT COUNT(*) FROM squad_players")
    result["total_squad_players"] = cursor.fetchone()[0]

conn.close()

with open("dossier_work/db_analysis.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print("DB analysis complete. Saved to dossier_work/db_analysis.json")
