with open('admin.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
scripts = re.findall(r'<script\b[^>]*>(.*?)</script>', text, re.DOTALL)
for s in scripts:
    if 'role' in s.lower() or 'guard' in s.lower() or 'admin' in s.lower():
        print("=== Script snippet in admin.html ===")
        print(s[:1000])

with open('app.py', 'r', encoding='utf-8') as f:
    app_text = f.read()

for m in re.finditer(r'@app\.route\([\'"][^\'"]*admin[^\'"]*[\'"].*?\).*?def\s+([a-zA-Z0-9_]+)', app_text, re.DOTALL):
    print("app.py admin route:", m.group(0))
