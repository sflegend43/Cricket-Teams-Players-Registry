with open('shell.js', 'r', encoding='utf-8') as f:
    print("=== SHELL.JS ===")
    print(f.read())

import json
with open('dossier_work/page_elements.json', 'r', encoding='utf-8') as f:
    pages = json.load(f)

for p, data in pages.items():
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()
    has_shell = 'shell.js' in html
    has_guard = 'localStorage' in html or 'cricketToken' in html or 'cricketUser' in html
    print(f"{p:22s} | has shell.js: {has_shell} | has inline auth check: {has_guard}")
