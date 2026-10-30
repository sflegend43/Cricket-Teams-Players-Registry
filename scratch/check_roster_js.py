with open('roster.js', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if any(w in line.lower() for w in ['feat-matches', 'feat-runs', 'feat-wickets', 'matchesplayed', 'runsscored', 'wicketstaken', 'stat']):
            print(f"{idx}: {line.strip()[:110]}")
