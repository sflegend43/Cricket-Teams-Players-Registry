import os

for fname in os.listdir('.'):
    if fname.endswith('.js') or fname.endswith('.html'):
        with open(fname, 'r', encoding='utf-8', errors='ignore') as f:
            for idx, line in enumerate(f):
                if 'openSquadSelectorModal' in line or 'data-a="pick"' in line or 'select squad' in line.lower():
                    print(f"{fname}:{idx+1}: {line.strip()[:100]}")
