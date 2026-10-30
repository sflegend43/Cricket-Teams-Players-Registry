with open('app.css', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if 'badge-role' in line:
            print(f"{idx}: {line.strip()[:100]}")
