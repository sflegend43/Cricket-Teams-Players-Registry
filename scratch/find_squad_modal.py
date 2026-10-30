with open('series.html', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if 'squad' in line.lower() and ('modal' in line.lower() or 'dialog' in line.lower() or 'id=' in line.lower()):
            print(f"{idx}: {line.strip()[:100]}")
