import re

with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

m = re.search(r'@app\.route\([\'"]/api/players[\'"],\s*methods=\[\'GET\'\]\).*?def\s+([a-zA-Z0-9_]+)\([^\)]*\):.*?(?=\ndef |\Z)', text, re.DOTALL)
if m:
    print(m.group(0))
else:
    print("GET /api/players not found")
