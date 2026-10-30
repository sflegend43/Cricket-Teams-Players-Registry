import os

for f in os.listdir('.'):
    if f.endswith(('.html', '.js')):
        with open(f, 'r', encoding='utf-8', errors='ignore') as file:
            content = file.read()
            if 'invite' in content.lower() or 'manager' in content.lower():
                matches = [l.strip() for l in content.splitlines() if any(k in l.lower() for k in ['team', 'select', 'manager', 'invite']) and ('<' in l or 'fetch' in l or 'document.get' in l)]
                if len(matches) > 0 and ('admin' in f or 'manager' in f):
                    print(f"=== {f} ===")
                    for m in matches[:10]:
                        print(" ", m[:100])
