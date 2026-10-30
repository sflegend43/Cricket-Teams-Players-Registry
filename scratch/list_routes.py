import re

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if '@app.route' in line:
        decorator = line.strip()
        # also get next line if def
        fn = lines[i+1].strip() if i+1 < len(lines) else ''
        print(f'{i+1}: {decorator} -> {fn}')
