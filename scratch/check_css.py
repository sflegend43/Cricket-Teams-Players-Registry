import os

for root, dirs, files in os.walk('.'):
    if any(p in root for p in ['.git', '.pytest_cache', '__pycache__', 'node_modules', '.agents', 'brain']):
        continue
    for f in files:
        if f.endswith('.css'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as file:
                for idx, line in enumerate(file, 1):
                    if any(w in line.lower() for w in ['stat-mini', 'pc-stats', 'sv-player-stats-strip', 'who-stat']):
                        print(f"{p}:{idx}: {line.strip()[:100]}")
