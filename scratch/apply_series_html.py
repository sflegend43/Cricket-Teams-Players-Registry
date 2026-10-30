import re

# 1. Update series.html
with open('series.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the squad-summary-box content in squadSelectModal
old_html = """                        <!-- Role Mix Pills -->
                        <div class="squad-mix-strip" id="ss-role-mix-strip" aria-label="Role mix"></div>
                    </div>"""

new_html = """                    </div>

                    <!-- Upgraded Squad Mix -->
                    <div class="squad-mix-wrap">
                        <div class="lbl">Squad mix</div>
                        <div class="roles" id="ss-role-mix-strip" aria-label="Role mix"></div>
                    </div>"""

# Normalize \r\n
content_norm = content.replace('\r\n', '\n')
old_html_norm = old_html.replace('\r\n', '\n')
new_html_norm = new_html.replace('\r\n', '\n')

if old_html_norm in content_norm:
    content_norm = content_norm.replace(old_html_norm, new_html_norm, 1)
    with open('series.html', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(content_norm.replace('\n', '\r\n'))
    print("series.html updated successfully!")
else:
    print("Warning: old_html not found in series.html")
