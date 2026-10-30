import re

with open('migrations.py', 'r', encoding='utf-8') as f:
    text = f.read()

matches = re.findall(r'if current_version < (\d+):.*?(?=if current_version <|\Z)', text, re.DOTALL)
print(f"Found {len(matches)} migrations")
for m in re.finditer(r'# Migration (\d+):\s*(.*?)\n.*?if current_version < \1:', text, re.DOTALL):
    print(f"v{m.group(1)}: {m.group(2)}")
