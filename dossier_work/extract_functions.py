import re
import json

py_files = ['app.py', 'rbac.py', 'migrations.py', 'media.py']
js_files = ['navbar.js', 'shell.js', 'auth.js', 'signup.js', 'teams.js', 'roster.js', 'players.js', 'series.js']

py_funcs = []
for p in py_files:
    with open(p, 'r', encoding='utf-8') as f:
        text = f.read()
    for m in re.finditer(r'def\s+([a-zA-Z0-9_]+)\s*\((.*?)\):', text):
        py_funcs.append({
            'file': p,
            'name': m.group(1),
            'params': m.group(2)
        })

js_funcs = []
for j in js_files:
    with open(j, 'r', encoding='utf-8') as f:
        text = f.read()
    for m in re.finditer(r'(?:function\s+([a-zA-Z0-9_]+)\s*\((.*?)\)|([a-zA-Z0-9_]+)\s*=\s*(?:async\s*)?\((.*?)\)\s*=>)', text):
        name = m.group(1) or m.group(3)
        params = m.group(2) or m.group(4)
        if name and name not in ['catch', 'if', 'for', 'while', 'switch']:
            js_funcs.append({
                'file': j,
                'name': name,
                'params': params
            })

print(f"Total Python functions: {len(py_funcs)}")
print(f"Total JS functions: {len(js_funcs)}")

with open('dossier_work/functions_extracted.json', 'w', encoding='utf-8') as f:
    json.dump({'python': py_funcs, 'javascript': js_funcs}, f, indent=2)
