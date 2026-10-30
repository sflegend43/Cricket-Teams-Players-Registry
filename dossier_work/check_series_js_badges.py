import re

with open('series.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l.lower() for k in ['squadstatus', 'badge', 'finalized', 'submitted', 'not started', 'draft']):
        if any(term in l for term in ['span', 'badge', 'Status', 'status']):
            print(f"Line {i+1}: {l.strip()}")
