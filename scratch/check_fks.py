import sqlite3

conn = sqlite3.connect('cricket_stats.db')
for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
    for fk in conn.execute(f"PRAGMA foreign_key_list({table})").fetchall():
        if fk[2] == 'users':
            print(f"{table}.{fk[3]} -> users.{fk[4]}")

# Also check who references South Africa manager
sa = conn.execute("SELECT id, fullname, email FROM users WHERE LOWER(teamName) = 'south africa'").fetchall()
print("South Africa users:", sa)
for u in sa:
    uid = u[0]
    print(f"Checking references to user {uid}...")
    for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
        for fk in conn.execute(f"PRAGMA foreign_key_list({table})").fetchall():
            if fk[2] == 'users':
                col = fk[3]
                count = conn.execute(f"SELECT COUNT(*) FROM {table} WHERE {col} = ?", (uid,)).fetchone()[0]
                if count > 0:
                    print(f"  Found {count} references in {table}.{col}")
