import re
import json

PAGES = [
    "index.html", "landing.html", "login.html", "signup.html",
    "register-manager.html", "teams.html", "roster.html",
    "players.html", "series.html", "admin.html", "profile.html"
]

all_page_elements = {}

for p in PAGES:
    with open(p, "r", encoding="utf-8") as f:
        html = f.read()
    
    # Extract page title
    title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
    page_title = title_match.group(1) if title_match else ""
    
    # Extract all IDs
    ids = re.findall(r'\bid=[\'"]([^\'"]+)[\'"]', html)
    
    # Extract forms
    forms = re.findall(r'<form\b[^>]*>', html, re.IGNORECASE)
    
    # Extract buttons
    buttons = re.findall(r'<button\b[^>]*>(.*?)</button>', html, re.DOTALL | re.IGNORECASE)
    button_info = []
    for btn in re.finditer(r'<button\b([^>]*)>(.*?)</button>', html, re.DOTALL | re.IGNORECASE):
        attrs = btn.group(1)
        text = re.sub(r'<[^>]+>', '', btn.group(2)).strip()
        id_m = re.search(r'id=[\'"]([^\'"]+)[\'"]', attrs)
        type_m = re.search(r'type=[\'"]([^\'"]+)[\'"]', attrs)
        button_info.append({
            "id": id_m.group(1) if id_m else "",
            "type": type_m.group(1) if type_m else "button",
            "text": text[:50],
            "attrs": attrs.strip()
        })
        
    # Extract inputs and selects
    inputs = []
    for inp in re.finditer(r'<(input|select|textarea)\b([^>]*)>', html, re.IGNORECASE):
        tag = inp.group(1).lower()
        attrs = inp.group(2)
        id_m = re.search(r'id=[\'"]([^\'"]+)[\'"]', attrs)
        name_m = re.search(r'name=[\'"]([^\'"]+)[\'"]', attrs)
        type_m = re.search(r'type=[\'"]([^\'"]+)[\'"]', attrs)
        placeholder_m = re.search(r'placeholder=[\'"]([^\'"]+)[\'"]', attrs)
        req = "required" in attrs.lower()
        inputs.append({
            "tag": tag,
            "id": id_m.group(1) if id_m else "",
            "name": name_m.group(1) if name_m else "",
            "type": type_m.group(1) if type_m else ("select" if tag == "select" else "text"),
            "placeholder": placeholder_m.group(1) if placeholder_m else "",
            "required": req
        })
        
    # Extract inline scripts
    scripts = re.findall(r'<script\b[^>]*>(.*?)</script>', html, re.DOTALL | re.IGNORECASE)
    inline_scripts = [s.strip() for s in scripts if s.strip() and not s.strip().startswith('src=')]
    
    all_page_elements[p] = {
        "title": page_title,
        "ids": ids,
        "buttons": button_info,
        "inputs": inputs,
        "forms_count": len(forms),
        "inline_script_count": len(inline_scripts),
        "inline_script_sample": [s[:200] for s in inline_scripts]
    }

with open("dossier_work/page_elements.json", "w", encoding="utf-8") as f:
    json.dump(all_page_elements, f, indent=2)

print("Page elements extracted for all 11 HTML pages. Saved to dossier_work/page_elements.json")
