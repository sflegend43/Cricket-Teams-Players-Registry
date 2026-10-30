import re

with open('players.html', 'r', encoding='utf-8') as f:
    text = f.read()

selects = re.findall(r'<select[^>]*id=[\'"]([^\'"]+)[\'"][^>]*>(.*?)</select>', text, re.DOTALL)
for sel_id, opts in selects:
    opt_vals = re.findall(r'<option[^>]*value=[\'"]([^\'"]*)[\'"][^>]*>(.*?)</option>', opts)
    print(f'Select #{sel_id}:')
    for val, label in opt_vals:
        print(f'   value="{val}" -> "{label.strip()}"')

# Also check bowling style input
inputs = re.findall(r'<input[^>]*id=[\'"]([^\'"]*bowl[^\'"]*)[\'"][^>]*>', text, re.IGNORECASE)
print('Bowling inputs:', inputs)
