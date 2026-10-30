with open('series.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'select' in l.lower() and 'squad' in l.lower():
        print(f"{i+1}: {l.strip()}")
    elif 'opensquad' in l.lower():
        print(f"{i+1}: {l.strip()}")
    elif 'havesquad' in l.lower() or 'savesquad' in l.lower():
        print(f"{i+1}: {l.strip()}")
