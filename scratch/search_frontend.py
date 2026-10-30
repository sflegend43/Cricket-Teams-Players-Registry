import os, re

frontend_files = [
    'index.html', 'players.html', 'teams.html', 'series.html', 'players.js', 'teams.js', 'series.js', 'roster.js', 'app.js', 'common.js', 'auth.js'
]

patterns = [
    re.compile(r'runs|wickets|matches', re.IGNORECASE)
]

for fname in frontend_files:
    if os.path.exists(fname):
        with open(fname, 'r', encoding='utf-8', errors='ignore') as f:
            for idx, line in enumerate(f, 1):
                if re.search(r'matchesplayed|runsscored|wicketstaken|\bwickets\b|\bruns\b|\bmatches\b', line, re.I):
                    print(f"{fname}:{idx}: {line.strip()[:120]}")
