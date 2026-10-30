with open('admin.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx, line in enumerate(lines, 1):
    if 'invite-team-select' in line or 'loadTeams' in line or 'populate' in line or 'fetch(' in line or 'teams' in line.lower() and ('select' in line.lower() or 'api' in line.lower()):
        print(f"{idx}: {line.strip()[:100]}")
