import re

with open('players.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's clean up whatever remains between edit-batting-position and edit-error
pattern = r'(</div>\s*</div>\r?\n)\s*<div class="form-group">\s*<label for="edit-wickets">[\s\S]*?</div>\s*</div>(\r?\n\s*<div class="form-error" id="edit-error")'
text = re.sub(pattern, r'\1\2', text)
with open('players.html', 'w', encoding='utf-8', newline='') as f:
    f.write(text)
print("Cleaned up remaining edit-wickets from players.html")
