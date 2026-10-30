import re

with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("=== SQUAD ROUTES IN APP.PY ===")
matches = re.findall(r'@app\.route\([\'"]([^\'"]*squad[^\'"]*)[\'"].*?\)\s*(?:@access[^\n]+\s*)*def\s+([a-zA-Z0-9_]+)\s*\((.*?)\):', text)
for m in matches:
    print(m)

# Find squad draft and submit functions
for func in ['save_own_squad_draft', 'submit_own_squad', 'get_own_squad', 'get_series_squad']:
    m = re.search(rf'def {func}\([^\)]*\):.*?(?=\ndef |\Z)', text, re.DOTALL)
    if m:
        print(f"\n--- {func} ---")
        print(m.group(0)[:1200])
