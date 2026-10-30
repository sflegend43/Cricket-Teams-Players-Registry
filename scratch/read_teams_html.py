import re

with open('teams.html', 'r', encoding='utf-8') as f:
    text = f.read()

print("Length of teams.html:", len(text))
ids = re.findall(r'id=["\']([^"\']+)["\']', text)
print("IDs in teams.html:", ids)

# Find all form controls and modals
modals = re.findall(r'<div[^>]*id=["\']([^"\']*[Mm]odal[^"\']*)["\'][^>]*>', text)
print("Modal IDs:", modals)
