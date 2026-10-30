import re

with open('roster.js', 'r', encoding='utf-8') as f:
    text = f.read()

ids = set(re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", text))
print("IDs in roster.js:", sorted(list(ids)))

with open('roster.html', 'r', encoding='utf-8') as f:
    rhtml = f.read()
h_ids = set(re.findall(r'id=["\']([^"\']+)["\']', rhtml))
print("IDs in roster.html:", sorted(list(h_ids)))
