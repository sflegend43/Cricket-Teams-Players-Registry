import re

with open('players.html', 'r', encoding='utf-8') as f:
    text = f.read()

for m in re.finditer(r'<[^>]*id=["\']([^"\']*bowl[^"\']*)["\'][^>]*>', text, re.I):
    print(m.group(0))
