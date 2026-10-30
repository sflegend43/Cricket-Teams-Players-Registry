import os, re

keywords = [
    'matchesPlayed', 'runsScored', 'wicketsTaken', 
    'feat-matches', 'feat-runs', 'feat-wickets',
    'edit-matches', 'edit-runs', 'edit-wickets'
]

for root, dirs, files in os.walk('.'):
    if any(p in root for p in ['.git', '.pytest_cache', '__pycache__', 'node_modules', '.agents', 'brain']):
        continue
    for f in files:
        if f.endswith(('.html', '.js', '.py')):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as file:
                lines = file.readlines()
                for idx, line in enumerate(lines, 1):
                    for kw in keywords:
                        if kw.lower() in line.lower():
                            print(f"{p}:{idx}: [{kw}] {line.strip()[:140]}")
                            break
