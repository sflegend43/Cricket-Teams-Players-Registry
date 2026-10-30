with open('players.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
start = text.find('id="playerModal"')
modal_chunk = text[start:start+3500]

selects = re.findall(r'<select[^>]*name=["\']([^"\']+)["\'][^>]*>.*?</select>', modal_chunk, re.DOTALL)
if not selects:
    selects = re.findall(r'<select[^>]*id=["\']([^"\']+)["\'][^>]*>.*?</select>', modal_chunk, re.DOTALL)

for m in re.finditer(r'<select[^>]*id=["\']([^"\']+)["\'][^>]*>(.*?)</select>', modal_chunk, re.DOTALL):
    s_id = m.group(1)
    opts = re.findall(r'<option[^>]*value=["\']([^"\']*)["\'][^>]*>(.*?)</option>', m.group(2))
    print(f"\nSelect #{s_id}:")
    for val, text in opts:
        print(f"  val='{val}' text='{text.strip()}'")
