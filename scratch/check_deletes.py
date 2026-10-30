import re

for fname in ['teams.js', 'players.js']:
    with open(fname, 'r', encoding='utf-8') as f:
        text = f.read()
    print(f"=== {fname} ===")
    for m in re.finditer(r'confirm\(', text):
        print(text[m.start()-50:m.start()+250])
