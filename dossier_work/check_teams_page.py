with open('teams.html', 'r', encoding='utf-8') as f:
    html = f.read()

with open('teams.js', 'r', encoding='utf-8') as f:
    js = f.read()

import re
print("=== TEAMS.HTML SEARCH ===")
for term in ['Men', 'Women', 'Gender', 'captain', 'win', 'loss', 'filter', 'pill']:
    matches = re.findall(rf'.{{0,40}}{term}.{{0,40}}', html, re.IGNORECASE)
    print(f"'{term}' in HTML: {len(matches)} matches")

print("\n=== TEAMS.JS SEARCH ===")
for term in ['Men', 'Women', 'captain', 'win', 'loss']:
    matches = re.findall(rf'.{{0,40}}{term}.{{0,40}}', js, re.IGNORECASE)
    print(f"'{term}' in JS: {len(matches)} matches")

# Let's inspect team card rendering in teams.js
m = re.search(r'function createTeamCard\([^\)]*\).*?\{.*?(?=\nfunction |\Z)', js, re.DOTALL)
if not m:
    m = re.search(r'renderTeamCard|createCard|renderTeams', js)
print("\n=== Team rendering in teams.js ===")
for m in re.finditer(r'function\s+([a-zA-Z0-9_]+)\s*\([^\)]*\)', js):
    print("Function:", m.group(1))
