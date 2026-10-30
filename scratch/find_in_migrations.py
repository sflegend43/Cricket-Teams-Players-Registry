with open('migrations.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx, line in enumerate(lines, 1):
    if any(k in line for k in ['matchesPlayed', 'runsScored', 'wicketsTaken']):
        print(f"migrations.py:{idx}: {line.strip()}")
