import re
import os

def process_css():
    with open('style.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # 1. Update font imports
    css = re.sub(r"@import url\('https://fonts.googleapis.com/css2\?family=Poppins.*?'\);\n", "", css)
    css = re.sub(r"@import url\('https://fonts.googleapis.com/css2\?family=Orbitron.*?'\);\n", "", css)
    
    new_import = "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Barlow+Condensed:wght@400;500;600;700&display=swap');\n"
    css = new_import + css

    # 2. Update :root tokens
    # Find the :root block and replace it
    new_root = """:root {
    --graphite:        #232326;
    --graphite-raised: #2a2a2d;
    --lime:            #ccff00;
    --ivory:           #fffff0;
    --line:            #3a3a3e;
    --muted:           #888888;
    --wicket-red:      #ff3333;

    --bg-dark:         var(--graphite);
    --bg-surface:      var(--graphite-raised);
    --card-bg:         var(--graphite-raised);
    --card-border:     var(--line);
    
    --primary:         var(--lime);
    --primary-light:   var(--lime);
    --primary-dark:    var(--lime);
    
    --success:         var(--lime);
    --danger:          var(--wicket-red);
    --red-ball:        var(--wicket-red);
    --red-ball-light:  var(--wicket-red);

    --gold:            var(--ivory);
    --gold-bright:     var(--ivory);
    --gold-dark:       var(--ivory);
    --flame:           var(--lime);
    --flame-light:     var(--lime);

    --neon-green:      var(--lime);
    --neon-blue:       var(--ivory);
    --neon-gold:       var(--ivory);

    --text:            var(--ivory);
    --text-muted:      var(--muted);

    --radius-card:     4px;
    --radius-input:    2px;
    --transition:      none;
}"""
    css = re.sub(r":root\s*\{[^}]+\}", new_root, css)

    # 3. Fonts replacement
    css = css.replace("'Poppins'", "'Inter'")
    css = css.replace("Poppins", "Inter")
    css = css.replace("'Orbitron'", "'Barlow Condensed'")
    css = css.replace("Orbitron", "Barlow Condensed")

    # 4. Tabular nums for body
    if "font-variant-numeric: tabular-nums;" not in css:
        css = css.replace("body {\n", "body {\n    font-variant-numeric: tabular-nums;\n")

    # 5. Remove backdrop-filter, text-shadow, box-shadow
    css = re.sub(r"\s*backdrop-filter:[^;]+;", "", css)
    css = re.sub(r"\s*-webkit-backdrop-filter:[^;]+;", "", css)
    css = re.sub(r"\s*text-shadow:[^;]+;", "", css)
    
    # Replace drop shadows with a 1px --line border
    # Since we can't easily know if the element already has a border, 
    # we just replace box-shadow with border
    css = re.sub(r"\s*box-shadow:[^;]+;", "\n    border: 1px solid var(--line);", css)

    # 6. Remove gradients
    css = re.sub(r"linear-gradient\([^)]+\)", "var(--graphite-raised)", css)
    css = re.sub(r"radial-gradient\([^)]+\)", "var(--graphite-raised)", css)

    # 7. Set border-radius to 2 or 4px (except status tags)
    # The prompt says "except status tags", in our CSS tags are `.badge-` or `.ai-badge`.
    # Let's just do a generic replace for px values >= 5
    def replace_radius(m):
        val = m.group(1)
        if val == "50%" or val == "999px": return m.group(0) # Keep circles and pills
        return "border-radius: 4px;"
    css = re.sub(r"border-radius:\s*([^;]+);", replace_radius, css)

    # Restore border-radius for badges and pills
    css = re.sub(r"(\.badge[^{]*\{[^}]*)border-radius: 4px;", r"\1border-radius: 999px;", css)
    css = re.sub(r"(\.ai-pill[^{]*\{[^}]*)border-radius: 4px;", r"\1border-radius: 999px;", css)
    css = re.sub(r"(\.ai-badge[^{]*\{[^}]*)border-radius: 4px;", r"\1border-radius: 999px;", css)
    css = re.sub(r"(\.status-tag[^{]*\{[^}]*)border-radius: 4px;", r"\1border-radius: 999px;", css)

    # 8. Delete stadium background
    css = re.sub(r"\.stadium-bg-overlay\s*\{[^}]+\}", ".stadium-bg-overlay { display: none; }", css)
    # Remove body::before gradient
    css = re.sub(r"body::before\s*\{[^}]+\}", "body::before { display: none; }", css)

    # 9. Reduced motion rule
    if "prefers-reduced-motion" not in css:
        reduced_motion = """\n@media (prefers-reduced-motion: reduce) {
  *, ::before, ::after {
    animation-delay: -1ms !important;
    animation-duration: 1ms !important;
    animation-iteration-count: 1 !important;
    background-attachment: initial !important;
    scroll-behavior: auto !important;
    transition-duration: 0s !important;
    transition-delay: 0s !important;
  }
}\n"""
        css += reduced_motion

    with open('style.css', 'w', encoding='utf-8') as f:
        f.write(css)

def process_html_files():
    html_files = [f for f in os.listdir('.') if f.endswith('.html')]
    for file in html_files:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace Google fonts links
        content = re.sub(r'<link href="https://fonts.googleapis.com/css2\?family=Poppins.*?rel="stylesheet">', '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Barlow+Condensed:wght@400;500;600;700&display=swap" rel="stylesheet">', content)
        
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)

if __name__ == '__main__':
    process_css()
    process_html_files()
    print("Phase 1 and 2 patches applied")
