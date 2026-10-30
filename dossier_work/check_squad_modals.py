with open('series.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re

# Find all modals in series.html
modals = re.findall(r'<div[^>]*class=[\'"][^\'"]*modal[^\'"]*[\'"][^>]*id=[\'"]([^\'"]+)[\'"]', html, re.IGNORECASE)
print("Modals in series.html (by modal class):", modals)
all_ids_with_modal = re.findall(r'id=[\'"]([^\'"]*[Mm]odal[^\'"]*)[\'"]', html)
print("All IDs with 'Modal' in series.html:", all_ids_with_modal)

# Check for captain/vice-captain in series.html and series.js
for fname in ['series.html', 'series.js']:
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()
    c_count = len(re.findall(r'captain', content, re.IGNORECASE))
    vc_count = len(re.findall(r'vice.?captain', content, re.IGNORECASE))
    print(f"{fname}: 'captain' mentions = {c_count}, 'vice-captain' mentions = {vc_count}")

# Check squad view modal structure in series.html and series.js
m_view = re.search(r'id=[\'"]squadViewModal[\'"].*?(?=<div[^>]*id=[\'"][a-zA-Z0-9_-]+Modal[\'"]|\Z)', html, re.DOTALL)
if m_view:
    print("\n=== squadViewModal HTML (first 1000 chars) ===")
    print(m_view.group(0)[:1000])

# Check squad select modal structure in series.html
m_select = re.search(r'id=[\'"]squadSelectModal[\'"].*?(?=<div[^>]*id=[\'"][a-zA-Z0-9_-]+Modal[\'"]|\Z)', html, re.DOTALL)
if m_select:
    print("\n=== squadSelectModal HTML (first 1000 chars) ===")
    print(m_select.group(0)[:1000])
