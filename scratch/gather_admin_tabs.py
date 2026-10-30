import re

with open('admin.html', 'r', encoding='utf-8') as f:
    txt = f.read()

tabs = re.findall(r'<button\b[^>]*role="tab"[^>]*>[\s\S]*?</button>', txt)
print("=== Admin Tabs ===")
for t in tabs:
    clean = re.sub(r'\s+', ' ', t).strip()
    print(" ", clean)

panels = re.findall(r'<section\b[^>]*role="tabpanel"[^>]*>', txt)
print("\n=== Admin Panels ===")
for p in panels:
    print(" ", p)
