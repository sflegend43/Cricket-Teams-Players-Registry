import sqlite3

conn = sqlite3.connect('cricket_stats.db')
for (tbl,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    cols = [r[1] for r in conn.execute(f"PRAGMA table_info({tbl})")]
    for c in cols:
        if any(w in c.lower() for w in ['run', 'wicket', 'match']):
            print(f"{tbl}.{c}")
