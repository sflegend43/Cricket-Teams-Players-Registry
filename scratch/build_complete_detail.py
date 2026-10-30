import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def strip_em_dashes(text: str) -> str:
    return text.replace('\u2014', ' - ').replace('—', ' - ')

with open(os.path.join(BASE_DIR, 'verification', '2', 'verified_fact_sheet.md'), 'r', encoding='utf-8') as f:
    fact_sheet = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'verification', '1', 'ANSWERS.md'), 'r', encoding='utf-8') as f:
    answers_r1 = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'verification', '2', 'ANSWERS_ROUND2.md'), 'r', encoding='utf-8') as f:
    answers_r2 = strip_em_dashes(f.read())

with open(os.path.join(BASE_DIR, 'complete-detail.md'), 'r', encoding='utf-8') as f:
    current_cd = f.read()

# Let's inspect what line replacements are needed in current_cd
print("Loaded existing complete-detail.md, length:", len(current_cd))
