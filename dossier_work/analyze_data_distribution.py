import sqlite3
import json

conn = sqlite3.connect("file:dossier_work/db_copy.sqlite?mode=ro", uri=True)
cursor = conn.cursor()

data_profile = {}

# 1. Teams
cursor.execute("SELECT teamName, country, headCoach, managerName, teamType, teamLogo, countryLogo, flagPath FROM Team")
teams = cursor.fetchall()
data_profile["teams"] = [
    {"teamName": r[0], "country": r[1], "headCoach": r[2], "managerName": r[3], "teamType": r[4], "teamLogo": r[5], "countryLogo": r[6], "flagPath": r[7]}
    for r in teams
]

# 2. Users
cursor.execute("SELECT id, fullname, email, role, teamName, status, avatarPath, created, lastLogin, createdBy FROM users")
users = cursor.fetchall()
data_profile["users"] = [
    {"id": r[0], "fullname": r[1], "email": r[2], "role": r[3], "teamName": r[4], "status": r[5], "avatarPath": r[6], "created": r[7], "lastLogin": r[8], "createdBy": r[9]}
    for r in users
]

# 3. Series
cursor.execute("SELECT seriesID, seriesName, seriesType, teamsCount FROM Series")
series = cursor.fetchall()
data_profile["series"] = [
    {"seriesID": r[0], "seriesName": r[1], "seriesType": r[2], "teamsCount": r[3]}
    for r in series
]

# 4. Players
cursor.execute("SELECT playerRole, COUNT(*) FROM Players GROUP BY playerRole")
data_profile["player_roles"] = cursor.fetchall()

cursor.execute("SELECT battingStyle, COUNT(*) FROM Players GROUP BY battingStyle")
data_profile["batting_styles"] = cursor.fetchall()

cursor.execute("SELECT bowlingStyle, COUNT(*) FROM Players GROUP BY bowlingStyle")
data_profile["bowling_styles"] = cursor.fetchall()

cursor.execute("SELECT battingOrder, COUNT(*) FROM Players GROUP BY battingOrder")
data_profile["batting_orders"] = cursor.fetchall()

cursor.execute("SELECT battingPosition, COUNT(*) FROM Players GROUP BY battingPosition")
data_profile["batting_positions"] = cursor.fetchall()

cursor.execute("SELECT teamName, COUNT(*) FROM Players GROUP BY teamName")
data_profile["players_per_team"] = cursor.fetchall()

# 5. Squad table
cursor.execute("SELECT * FROM Squad")
data_profile["squad_table"] = cursor.fetchall()

# 6. SquadSubmission table
cursor.execute("SELECT status, COUNT(*) FROM SquadSubmission GROUP BY status")
data_profile["squad_submission_statuses"] = cursor.fetchall()

# 7. Invitations
cursor.execute("SELECT id, teamName, email, createdAt, expiresAt, usedAt, revokedAt FROM invitations")
data_profile["invitations"] = cursor.fetchall()

# 8. App settings
cursor.execute("SELECT * FROM app_settings")
data_profile["app_settings"] = cursor.fetchall()

# 9. Contact messages
cursor.execute("SELECT * FROM contact_messages")
data_profile["contact_messages"] = cursor.fetchall()

conn.close()

with open("dossier_work/data_profile.json", "w", encoding="utf-8") as f:
    json.dump(data_profile, f, indent=2)

print("Saved dossier_work/data_profile.json")
