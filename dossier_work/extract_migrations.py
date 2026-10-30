import re
import json

with open("migrations.py", "r", encoding="utf-8") as f:
    text = f.read()

# Find all migration definitions or step functions
migrations = []
# Look for m_v* or migrate_* or migration steps
matches = re.finditer(r'def\s+(m_v\d+|migrate_\w+|step_\d+)\([^\)]*\):.*?(?=\ndef |\Z)', text, re.DOTALL)
for m in matches:
    name = m.group(1)
    body = m.group(0)
    migrations.append({
        "name": name,
        "code": body[:500]
    })

print(f"Total migration functions found: {len(migrations)}")

# Also look for version numbers and docstrings
for line in text.splitlines():
    if 'def ' in line or 'v' in line and 'migration' in line.lower() or 'schema_version' in line:
        print(" ", line[:100])

with open("dossier_work/migrations_summary.txt", "w", encoding="utf-8") as f:
    f.write(text)
