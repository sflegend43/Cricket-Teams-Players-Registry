# scratch/build_master_documents.py
# Generator script to update complete-detail.md and implementation_plan.md
# based on verified_fact_sheet.md, ANSWERS.md (Q1-Q94), and ANSWERS_ROUND2.md (C1-C18).
# Enforces antislop R-02 (zero em dashes).

import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def strip_em_dashes(text: str) -> str:
    # Replace em dashes with standard hyphens surrounded by spaces or appropriate punctuation
    return text.replace('\u2014', ' - ').replace('—', ' - ')

def load_verification_sources():
    with open(os.path.join(BASE_DIR, 'verification', '2', 'verified_fact_sheet.md'), 'r', encoding='utf-8') as f:
        fact_sheet = f.read()
    with open(os.path.join(BASE_DIR, 'verification', '1', 'ANSWERS.md'), 'r', encoding='utf-8') as f:
        answers_r1 = f.read()
    with open(os.path.join(BASE_DIR, 'verification', '2', 'ANSWERS_ROUND2.md'), 'r', encoding='utf-8') as f:
        answers_r2 = f.read()
    return strip_em_dashes(fact_sheet), strip_em_dashes(answers_r1), strip_em_dashes(answers_r2)

print("Verification loader ready.")
