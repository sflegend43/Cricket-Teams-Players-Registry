import re

for fname in ['teams.js', 'players.js']:
    with open(fname, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    print(f"=== {fname} ===")
    for i, line in enumerate(lines):
        if 'DELETE' in line or 'delete' in line.lower() and ('fetch' in line or 'modal' in line or 'btn' in line or 'confirm' in line):
            print(f"{i+1}: {line.strip()[:100]}")
