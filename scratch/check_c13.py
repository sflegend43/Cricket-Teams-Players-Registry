with open('series.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
ids = re.findall(r'id=["\']([^"\']+)["\']', text)
print("IDs in series.html:", ids)

modals = re.findall(r'<div[^>]*id=["\']([^"\']*[Mm]odal[^"\']*)["\'][^>]*>', text)
print("Modals in series.html:", modals)
