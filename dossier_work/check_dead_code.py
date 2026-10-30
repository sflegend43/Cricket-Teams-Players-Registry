import os
import re

targets = [
    'transitions.js', 'DataSync', 'ball-recorded', 'match-completed', 'match-created',
    '/api/events', '/api/changes', 'api/changes', '/api/events/ticket',
    '/api/auth/me', '/assignment', '/api/squads', '/api/seed', '/api/dev/reset',
    'EventSource'
]

results = {t: [] for t in targets}

for dirpath, dirnames, filenames in os.walk('.'):
    dirnames[:] = [d for d in dirnames if d not in ['.git', '.pytest_cache', '__pycache__', 'node_modules', 'dossier_work']]
    for f in filenames:
        if f.endswith(('.html', '.js', '.css', '.py')):
            path = os.path.normpath(os.path.join(dirpath, f)).replace('\\', '/')
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as file:
                    content = file.read()
                for t in targets:
                    if t in content:
                        results[t].append(path)
            except Exception:
                pass

print("=== DEAD CODE REFERENCES SEARCH ===")
for t, matches in results.items():
    print(f"'{t}': found in {len(matches)} files -> {matches}")
