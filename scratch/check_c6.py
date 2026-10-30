import sqlite3

conn = sqlite3.connect('cricket_stats.db')
ddl = conn.execute("SELECT sql FROM sqlite_master WHERE name='audit_log'").fetchone()[0]
print("audit_log DDL:")
print(ddl)

fks = conn.execute("PRAGMA foreign_key_list(audit_log)").fetchall()
print("\nforeign_key_list(audit_log):", fks)
