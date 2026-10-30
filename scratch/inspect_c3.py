import sqlite3

conn = sqlite3.connect('cricket_stats.db')
cursor = conn.cursor()

print('--- TEAMS ---')
cursor.execute('SELECT teamName, country, headCoach, managerName, (SELECT COUNT(*) FROM Players WHERE Players.teamName = Team.teamName) as pc FROM Team')
teams = cursor.fetchall()
print(f'Total teams: {len(teams)}')
for t in teams:
    print(' ', t)

cursor.execute("SELECT 1 FROM Team WHERE teamName LIKE '%Ireland%'")
print('Ireland exists in Team?:', cursor.fetchall())

print('--- SERIES ---')
cursor.execute('SELECT seriesID, seriesName, seriesType, teamsCount, (SELECT COUNT(*) FROM SeriesTeams WHERE SeriesTeams.seriesID = Series.seriesID) as tc FROM Series')
series = cursor.fetchall()
print(f'Total series: {len(series)}')
real_series = [s for s in series if not any(x in s[1] for x in ['Test', 'Log', 'Auto', 'Fixture', 'Mock', 'Section', 'Temp', 'Trophy Section'])]
print(f'Real tournaments: {len(real_series)}')
for s in real_series:
    print(' ', s)

print('--- USERS ---')
cursor.execute('SELECT userID, email, role, teamName, isRevoked FROM users')
users = cursor.fetchall()
print(f'Total users: {len(users)}')
real_users = [u for u in users if not any(u[1].startswith(x) for x in ['test_', 'fan_s', 'fan_', 'mgr_s', 'mgr_', 'aus_mgr', 'attacker_', 'audit_test', 'testadmin', 'newmgr', 'temp', 'dummy', 'fresh_'])]
print(f'Seed/Real users: {len(real_users)}')
for u in real_users:
    print(' ', u)
