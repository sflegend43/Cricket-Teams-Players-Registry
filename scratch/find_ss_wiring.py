with open('series.js', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if 'ss-btn' in line or 'ss-player-search' in line or 'ss-role-tabs' in line:
            print(f"{idx}: {line.strip()[:100]}")
