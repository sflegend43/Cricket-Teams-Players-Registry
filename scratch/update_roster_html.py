import re

with open('roster.html', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = r'\r?\n\s*<div class="feat-spec-row stats-row">[\s\S]*?</div>\s*</div>\s*</div>'
match = re.search(r'\r?\n\s*<div class="feat-spec-row stats-row">[\s\S]*?</div>\r?\n\s*</div>', text)
if match:
    text = text[:match.start()] + text[match.end():]
    with open('roster.html', 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print("Successfully removed stats-row from roster.html")
else:
    print("Pattern not matched in roster.html")
