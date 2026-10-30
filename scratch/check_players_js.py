with open('players.js', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if any(w in line.lower() for w in ['matchesplayed', 'runsscored', 'wicketstaken', 'edit-matches', 'edit-runs', 'edit-wickets', 'pc-stat']):
            print(f"{idx}: {line.strip()[:110]}")
