# scratch/test_transform.py
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(BASE_DIR, 'complete-detail.md'), 'r', encoding='utf-8') as f:
    text = f.read()

print("Original length:", len(text))
