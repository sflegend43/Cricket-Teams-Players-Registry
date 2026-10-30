import sqlite3
import json

conn = sqlite3.connect('cricket_stats.db')
conn.row_factory = sqlite3.Row

print("=== Q8: sqlite_master items ===")
items = conn.execute("SELECT name, type FROM sqlite_master ORDER BY type, name").fetchall()
for it in items:
    print(f"[{it['type']}] {it['name']}")

print("\n=== Q9 & Q10: Tables and row counts ===")
tables = [it['name'] for it in items if it['type'] == 'table' and not it['name'].startswith('sqlite_')]
print(f"Total tables: {len(tables)}")
for t in tables:
    count = conn.execute(f"SELECT COUNT(*) as c FROM {t}").fetchone()['c']
    sql = conn.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (t,)).fetchone()['sql']
    print(f"\n--- TABLE: {t} (row count: {count}) ---")
    print(sql)

print("\n=== Q11: Triggers & Indexes ===")
trigs = conn.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger' ORDER BY name").fetchall()
print(f"Triggers count: {len(trigs)}")
for tr in trigs:
    print(f"--- TRIGGER {tr['name']} on {tr['tbl_name']} ---")
    print(tr['sql'])

idxs = conn.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL ORDER BY name").fetchall()
print(f"Explicit Indexes count: {len(idxs)}")
for idx in idxs:
    print(f"--- INDEX {idx['name']} on {idx['tbl_name']} ---")
    print(idx['sql'])

print("\n=== Q12: Schema Version ===")
v = conn.execute("SELECT MAX(version) as v FROM schema_version").fetchone()['v']
print(f"schema_version MAX: {v}")
all_v = conn.execute("SELECT * FROM schema_version ORDER BY version").fetchall()
for row in all_v:
    print(dict(row))

print("\n=== Q13: Series Columns ===")
cols_s = [dict(r) for r in conn.execute("PRAGMA table_info(Series)").fetchall()]
for c in cols_s:
    print(c['name'], c['type'])

print("\n=== Q14: Team Columns ===")
cols_t = [dict(r) for r in conn.execute("PRAGMA table_info(Team)").fetchall()]
for c in cols_t:
    print(c['name'], c['type'])

print("\n=== Q15: Players Columns ===")
cols_p = [dict(r) for r in conn.execute("PRAGMA table_info(Players)").fetchall()]
for c in cols_p:
    print(c['name'], c['type'])

print("\n=== Q16: Distinct playerRole ===")
roles = conn.execute("SELECT playerRole, COUNT(*) as c FROM Players GROUP BY playerRole").fetchall()
for r in roles:
    print(repr(r['playerRole']), r['c'])

print("\n=== Q17: Distinct battingOrder, battingStyle, bowlingStyle, seriesType ===")
print("battingOrder:", [r[0] for r in conn.execute("SELECT DISTINCT battingOrder FROM Players").fetchall()])
print("battingStyle:", [r[0] for r in conn.execute("SELECT DISTINCT battingStyle FROM Players").fetchall()])
print("bowlingStyle:", [r[0] for r in conn.execute("SELECT DISTINCT bowlingStyle FROM Players").fetchall()])
print("seriesType:", [r[0] for r in conn.execute("SELECT DISTINCT seriesType FROM Series").fetchall()])

print("\n=== Q18: Teams and player counts ===")
teams = conn.execute('''
    SELECT t.teamName, t.country, t.headCoach, t.managerName, t.teamType,
           (SELECT COUNT(*) FROM Players p WHERE p.teamName = t.teamName COLLATE NOCASE) as playerCount
    FROM Team t
    ORDER BY t.teamName
''').fetchall()
for t in teams:
    print(dict(t))

print("\n=== Q19: Users ===")
users = conn.execute("SELECT id, fullname, email, role, teamName, status, created, lastLogin FROM users ORDER BY id").fetchall()
for u in users:
    print(dict(u))

print("\n=== Q19: Series & Squad Submissions ===")
series_list = conn.execute("SELECT seriesID, seriesName, seriesType, teamsCount FROM Series").fetchall()
for s in series_list:
    print(dict(s))
    subs = conn.execute("SELECT teamName, status, updated, finalizedAt FROM SquadSubmission WHERE seriesID = ?", (s['seriesID'],)).fetchall()
    for sub in subs:
        print("  ->", dict(sub))

print("\n=== Q21: Row counts in change_log and audit_log ===")
cl_c = conn.execute("SELECT COUNT(*) as c FROM change_log").fetchone()['c']
al_c = conn.execute("SELECT COUNT(*) as c FROM audit_log").fetchone()['c']
print("change_log count:", cl_c)
print("audit_log count:", al_c)
