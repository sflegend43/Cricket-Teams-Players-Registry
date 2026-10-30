import re

with open('landing.html', 'r', encoding='utf-8') as f:
    text = f.read()

links = re.findall(r'<a\b[^>]*href=[\'"]([^\'"]+)[\'"][^>]*>(.*?)</a>', text, re.DOTALL)
for href, label in links:
    clean = re.sub(r'<[^>]+>', '', label).strip()
    print(f"{href:30s} -> {clean}")

buttons = re.findall(r'<button\b[^>]*>(.*?)</button>', text, re.DOTALL)
for b in buttons:
    clean = re.sub(r'<[^>]+>', '', b).strip()
    print(f"BUTTON: {clean}")
