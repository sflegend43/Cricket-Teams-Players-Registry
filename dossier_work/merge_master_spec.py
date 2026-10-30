# -*- coding: utf-8 -*-
"""
Merges part_00.md through part_25.md into CRICKET_REGISTRY_MASTER_SPEC.md
and runs quality gate checks.
"""
import os
import hashlib

dossier_dir = 'dossier_work'
master_file = 'CRICKET_REGISTRY_MASTER_SPEC.md'

parts = [f"part_{i:02d}.md" for i in range(26)]
missing = [p for p in parts if not os.path.exists(os.path.join(dossier_dir, p))]

if missing:
    print(f"ERROR: Missing parts: {missing}")
    exit(1)

merged_content = []
header = """# CRICKET TEAM & PLAYER REGISTRY SYSTEM
## Complete Evidence-Based Master Specification & System Dossier
### Single Source of Truth for UET Lahore 41-Page SRS Report Generation

> **Document Status:** Authoritative Forensic Specification  
> **Target Date:** 26 October 2026  
> **Scope:** Complete analysis of existing web application (`app.py`, `rbac.py`, `migrations.py`, `media.py`, `cricket_stats.db`, 11 HTML pages, 14 JS files, 4 CSS files).  
> **Usage Note:** This file serves as the comprehensive and singular reference for AI chatbots (Claude, ChatGPT, etc.) generating the formal SRS document.  

---

"""
merged_content.append(header)

for p in parts:
    path = os.path.join(dossier_dir, p)
    with open(path, 'r', encoding='utf-8') as f:
        part_text = f.read().strip()
    merged_content.append(part_text)
    merged_content.append("\n\n---\n\n")

full_text = "".join(merged_content)

with open(master_file, 'w', encoding='utf-8') as f:
    f.write(full_text)

print(f"Successfully generated {master_file}")
print(f"Total characters: {len(full_text)}")
print(f"Total lines: {len(full_text.splitlines())}")
print(f"Total file size: {os.path.getsize(master_file):,} bytes")
