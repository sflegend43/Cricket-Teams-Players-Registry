import json

with open('dossier_work/full_schema.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

for t, data in d['tables'].items():
    cols = [c['name'] + ' (' + c['type'] + ')' for c in data['columns']]
    print(f"=== {t} ({data['row_count']} rows) ===")
    print("  COLS: " + ", ".join(cols))
    if data['foreign_keys']:
        print("  FKS:  " + json.dumps(data['foreign_keys']))
    if data['indexes']:
        print("  IDXS: " + json.dumps(data['indexes']))
