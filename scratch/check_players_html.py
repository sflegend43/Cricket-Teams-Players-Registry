with open('players.html', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if any(w in line.lower() for w in ['run', 'wicket', 'match', 'stat']):
            print(f"{idx}: {line.strip()[:100]}")
