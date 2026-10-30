with open('series.js', 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f, 1):
        if 'data-a="pick"' in l or "data-a='pick'" in l or "=== 'pick'" in l:
            print(f"{idx}: {l.strip()[:100]}")
