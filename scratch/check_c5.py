import urllib.request, json, sqlite3

# 1. Login as admin
login_req = urllib.request.Request(
    'http://127.0.0.1:5001/api/login',
    data=json.dumps({'email': 'admin@cricket.com', 'password': 'admin123'}).encode(),
    headers={'Content-Type': 'application/json'}
)
token = json.loads(urllib.request.urlopen(login_req).read())['token']

# 2. Call /api/stats/overview
stats_req = urllib.request.Request(
    'http://127.0.0.1:5001/api/stats/overview',
    headers={'Authorization': f'Bearer {token}'}
)
res = json.loads(urllib.request.urlopen(stats_req).read())
print("API Response:", res)

# 3. Check underlying SQL in app.py:1470-1483
conn = sqlite3.connect('cricket_stats.db')
players = conn.execute("SELECT COUNT(*) as c FROM Players").fetchone()[0]
teams = conn.execute("SELECT COUNT(*) as c FROM Team").fetchone()[0]
squads = conn.execute("SELECT COUNT(DISTINCT teamName) as c FROM Players WHERE teamName IS NOT NULL").fetchone()[0]
series = conn.execute("SELECT COUNT(*) as c FROM Series").fetchone()[0]
squad_table = conn.execute("SELECT COUNT(*) as c FROM Squad").fetchone()[0]

print("Direct SQL counts:")
print(f"players (SELECT COUNT(*) FROM Players): {players}")
print(f"teams (SELECT COUNT(*) FROM Team): {teams}")
print(f"squads (SELECT COUNT(DISTINCT teamName) FROM Players WHERE teamName IS NOT NULL): {squads}")
print(f"series (SELECT COUNT(*) FROM Series): {series}")
print(f"Squad table row count: {squad_table}")
