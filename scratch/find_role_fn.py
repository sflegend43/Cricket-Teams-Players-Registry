with open('series.js', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if 'getRoleBadgeClass' in line or 'roleBadge' in line:
            print(f"{idx}: {line.strip()[:100]}")
