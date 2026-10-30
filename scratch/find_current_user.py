with open('series.js', 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f, 1):
        if 'currentUser' in l:
            print(f"{idx}: {l.strip()[:100]}")
