for fname in ['teams.html', 'teams.js', 'index.html', 'landing.html', 'admin.html', 'profile.html']:
    with open(fname, 'r', encoding='utf-8', errors='ignore') as f:
        for idx, line in enumerate(f, 1):
            if any(w in line.lower() for w in ['matchesplayed', 'runsscored', 'wicketstaken', 'runs', 'wickets']):
                print(f"{fname}:{idx}: {line.strip()[:100]}")
