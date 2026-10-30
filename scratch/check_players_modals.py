import re

with open('players.html', 'r', encoding='utf-8') as f:
    text = f.read()

modals = re.findall(r'<div[^>]*id=["\']([^"\']*[Mm]odal[^"\']*)["\'][^>]*>', text)
print("Modals in players.html:", modals)

for m_id in modals:
    print(f"\n=== Modal: {m_id} ===")
    start = text.find(f'id="{m_id}"')
    chunk = text[start:start+4000]
    selects = re.finditer(r'<select[^>]*id=["\']([^"\']+)["\'][^>]*>(.*?)</select>', chunk, re.DOTALL)
    for s in selects:
        print(f"  Select #{s.group(1)}:")
        opts = re.findall(r'<option[^>]*value=["\']([^"\']*)["\'][^>]*>(.*?)</option>', s.group(2))
        for val, t in opts:
            print(f"    value='{val}' -> '{t.strip()}'")
