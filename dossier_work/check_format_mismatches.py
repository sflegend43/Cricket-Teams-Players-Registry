import re

with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Find normalization functions in app.py
for func in ['normalize_batting_pos', 'display_batting_pos', 'create_player', 'update_player']:
    m = re.search(rf'def {func}\([^\)]*\):.*?(?=\ndef |\Z)', text, re.DOTALL)
    if m:
        print(f"=== {func} ===")
        print(m.group(0)[:1200])

# Inspect players.html form dropdowns
with open('players.html', 'r', encoding='utf-8') as f:
    p_html = f.read()

selects = re.findall(r'<select\b[^>]*id=[\'"]([^\'"]+)[\'"][^>]*>(.*?)</select>', p_html, re.DOTALL)
print("\n=== SELECTS in players.html ===")
for s_id, s_body in selects:
    options = re.findall(r'<option\b[^>]*value=[\'"]([^\'"]*)[\'"][^>]*>(.*?)</option>', s_body)
    print(f"Select #{s_id}:", options)
