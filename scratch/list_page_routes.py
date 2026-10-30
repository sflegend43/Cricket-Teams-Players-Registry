import re

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

routes = []
for i, line in enumerate(lines):
    if line.strip().startswith('@app.route('):
        route_decorator = line.strip()
        # Find following def
        j = i + 1
        while j < len(lines) and not lines[j].strip().startswith('def '):
            j += 1
        if j < len(lines):
            fn_name = lines[j].strip()
            routes.append((i+1, route_decorator, fn_name))

for r in routes:
    if 'serve_' in r[2] or '.html' in r[1] or r[1] in ["@app.route('/')", "@app.route('/landing')", "@app.route('/dashboard')", "@app.route('/admin')", "@app.route('/profile')", "@app.route('/series')", "@app.route('/roster')", "@app.route('/teams/<path:team_name>/roster')", "@app.route('/register-manager')"]:
        print(f"Line {r[0]}: {r[1]} -> {r[2]}")
