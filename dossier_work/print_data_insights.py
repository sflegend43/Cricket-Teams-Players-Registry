import json

with open('dossier_work/data_profile.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

print("=== TEAMS (11 rows) ===")
for t in d['teams']:
    print(f"  {t['teamName']} | Country: {t['country']} | Coach: {t['headCoach']} | Manager: {t['managerName']} | Type: {t['teamType']} | Flag: {t['flagPath']}")

print("\n=== PLAYERS ROLES ===")
print("  Roles:", d['player_roles'])
print("  Batting Styles:", d['batting_styles'])
print("  Bowling Styles:", d['bowling_styles'])
print("  Batting Orders:", d['batting_orders'])
print("  Batting Positions:", d['batting_positions'])
print("  Players per team:", d['players_per_team'])

print("\n=== SQUAD TABLE (10 rows) ===")
for sq in d['squad_table']:
    print(" ", sq)

print("\n=== SQUAD SUBMISSIONS STATUSES ===")
print(" ", d['squad_submission_statuses'])

print("\n=== USERS SUMMARY ===")
print(f"  Total users: {len(d['users'])}")
real_users = []
test_users = []
for u in d['users']:
    if u['id'] <= 5 or u['email'] in ['admin@cricket.com', 'admin@cricketstats.com'] or u['role'] == 'admin':
        real_users.append(u)
    elif 'test' in u['email'].lower() or 'temp' in u['email'].lower() or 'dummy' in u['email'].lower() or 'fan' in u['email'].lower():
        test_users.append(u)
    else:
        real_users.append(u)

print(f"  Real/Seed Users count: {len(real_users)}")
print(f"  Test Users count: {len(test_users)}")
print("  First 10 users:")
for u in d['users'][:10]:
    print(f"    ID: {u['id']}, Email: {u['email']}, Fullname: {u['fullname']}, Role: {u['role']}, Team: {u['teamName']}, Status: {u['status']}")

print("\n=== SERIES SUMMARY ===")
print(f"  Total series: {len(d['series'])}")
real_series = [s for s in d['series'] if not any(x in s['seriesName'].lower() for x in ['test', 'squad series', 'pytest', 'tseries'])]
print(f"  Real series count: {len(real_series)}")
print(f"  Test series count: {len(d['series']) - len(real_series)}")
print("  Real series list:")
for s in real_series:
    print(f"    ID: {s['seriesID']}, Name: {s['seriesName']}, Type: {s['seriesType']}, TeamsCount: {s['teamsCount']}")

print("\n=== INVITATIONS (10 rows) ===")
for inv in d['invitations']:
    print(" ", inv)

print("\n=== APP SETTINGS ===")
for s in d['app_settings']:
    print(" ", s)

print("\n=== CONTACT MESSAGES ===")
for cm in d['contact_messages']:
    print(" ", cm)
