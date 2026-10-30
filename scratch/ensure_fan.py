import sqlite3
from werkzeug.security import generate_password_hash
conn = sqlite3.connect('cricket_stats.db')
user = conn.execute("SELECT id FROM users WHERE email='fan@test.com'").fetchone()
if not user:
    conn.execute("INSERT INTO users (fullname, email, password, role, status) VALUES ('Fan Test', 'fan@test.com', ?, 'fan', 'active')",
                 (generate_password_hash('password123'),))
    conn.commit()
    print('Created fan@test.com')
else:
    print('fan@test.com exists')
conn.close()
