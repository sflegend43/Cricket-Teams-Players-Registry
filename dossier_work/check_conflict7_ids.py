import json

with open('dossier_work/page_elements.json', 'r', encoding='utf-8') as f:
    pages = json.load(f)

for p, data in pages.items():
    modal_ids = [i for i in data['ids'] if 'modal' in i.lower()]
    print(f"=== {p} ({len(data['ids'])} total IDs) ===")
    print("  Modal IDs:", modal_ids)
