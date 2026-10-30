from bs4 import BeautifulSoup
import re

for fname in ['signup.html', 'register-manager.html', 'login.html']:
    print(f"=== {fname} ===")
    content = open(fname, encoding='utf-8').read()
    # Find all inputs
    inputs = re.findall(r'<input\b[^>]*>', content)
    for inp in inputs:
        print(" ", inp)
