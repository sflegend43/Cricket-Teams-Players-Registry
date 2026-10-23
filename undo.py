import os
import re
import subprocess

html_files = [f for f in os.listdir('.') if f.endswith('.html')]
for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace fonts back to Poppins and Orbitron
    content = content.replace('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Barlow+Condensed:wght@400;500;600;700&display=swap" rel="stylesheet">', '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">\n    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&display=swap" rel="stylesheet">')
    
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

subprocess.run(["git", "checkout", "--", "style.css"])
print("Undid Phase 1 and 2 changes.")
