import re

with open('admin.html', 'r', encoding='utf-8') as f:
    text = f.read()

ids = re.findall(r'id=["\']([^"\']+)["\']', text)
buttons = re.findall(r'<button[^>]*>.*?</button>', text, re.DOTALL)
forms = re.findall(r'<form[^>]*>.*?</form>', text, re.DOTALL)
inputs = re.findall(r'<input[^>]*>', text)
tables = re.findall(r'<table[^>]*>.*?</table>', text, re.DOTALL)

print(f"Total IDs: {len(ids)}")
print("IDs:", ids)
print(f"Buttons count: {len(buttons)}")
print(f"Forms count: {len(forms)}")
print(f"Inputs count: {len(inputs)}")
print(f"Tables count: {len(tables)}")
