import sqlite3

c = sqlite3.connect('cricket_stats.db')
print('Schema Version:', c.execute('SELECT MAX(version) FROM schema_version').fetchone()[0])
tables = sorted([t[0] for t in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()])
print('Tables count:', len(tables))
print('Tables:', tables)
print('Notifications table exists?', 'notifications' in tables)
print('Columns in Series:', [r[1] for r in c.execute("PRAGMA table_info(Series)").fetchall()])
print('Columns in Players:', [r[1] for r in c.execute("PRAGMA table_info(Players)").fetchall()])
