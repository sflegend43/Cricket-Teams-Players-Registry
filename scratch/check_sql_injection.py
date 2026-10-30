import re

files = ['app.py', 'rbac.py', 'migrations.py']
for fname in files:
    with open(fname, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if 'execute(' in line:
            # check the line and following lines up to ')'
            chunk = "".join(lines[i:min(len(lines), i+6)])
            if any(k in chunk for k in ['%s', ' + ', '.format(', 'f"', "f'"]):
                print(f"{fname}:{i+1}: {line.strip()}")
