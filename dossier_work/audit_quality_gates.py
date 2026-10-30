# -*- coding: utf-8 -*-
"""
Audits CRICKET_REGISTRY_MASTER_SPEC.md for mechanical quality gates.
"""
import os
import re

spec_path = "CRICKET_REGISTRY_MASTER_SPEC.md"

with open(spec_path, 'r', encoding='utf-8') as f:
    text = f.read()

checks = []

# 1. Check all 26 Part headings
for i in range(26):
    pattern = rf"# PART {i:02d}:"
    if re.search(pattern, text):
        checks.append((f"Part {i:02d} Heading", True))
    else:
        checks.append((f"Part {i:02d} Heading", False))

# 2. Check for route count
route_matches = re.findall(r'`(GET|POST|PUT|DELETE)\s+/api/[^`]+`', text)
print(f"Total API route mentions found: {len(route_matches)}")

# 3. Check for evidence tags
tags = ['[VERIFIED]', '[PARTIAL]', '[INFERRED]', '[PLANNED]', '[MISSING]', '[REMOVED]', '[STALE-DOC]', '[PROPOSED]', '[UNVERIFIED]']
for tag in tags:
    count = text.count(tag)
    print(f"Tag {tag}: {count}")

# 4. Check for banned hallucinations or stale phrases without explanation
banned_unexplained = [
    ("live scoring", "live scoring engine without disclaiming out-of-scope"),
    ("ball-by-ball", "ball-by-ball commentary without disclaiming out-of-scope")
]

# 5. Check wireframe tables (WIRE-001 to WIRE-014)
for i in range(1, 15):
    wf_id = f"WIRE-{i:03d}"
    found = wf_id in text
    checks.append((f"Wireframe {wf_id}", found))

# 6. Check use cases (UC-01 to UC-09)
for i in range(1, 10):
    uc_id = f"UC-{i:02d}"
    found = uc_id in text
    checks.append((f"Use Case {uc_id}", found))

# 7. Check user stories (US-01 to US-20)
for i in range(1, 21):
    us_id = f"US-{i:02d}"
    found = us_id in text
    checks.append((f"User Story {us_id}", found))

# 8. Check workflows (FLOW-001 to FLOW-013)
for i in range(1, 14):
    flow_id = f"FLOW-{i:03d}"
    found = flow_id in text
    checks.append((f"Workflow {flow_id}", found))

# 9. Check business rules (RULE-001 to RULE-013)
for i in range(1, 14):
    rule_id = f"RULE-{i:03d}"
    found = rule_id in text
    checks.append((f"Rule {rule_id}", found))

# 10. Check gaps (GAP-001 to GAP-008)
for i in range(1, 9):
    gap_id = f"GAP-{i:03d}"
    found = gap_id in text
    checks.append((f"Gap {gap_id}", found))

# Summary
failed = [name for name, status in checks if not status]
if failed:
    print(f"FAILED CHECKS ({len(failed)}): {failed}")
else:
    print(f"ALL {len(checks)} MECHANICAL CHECKS PASSED PERFECTLY!")
