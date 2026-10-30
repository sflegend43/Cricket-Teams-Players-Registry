with open('series.js', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if 'events' in line.lower() or 'change' in line.lower() or 'addEventListener' in line:
            if 'click' not in line and 'change' in line.lower():
                print(f"{idx+1}: {line.strip()[:100]}")
