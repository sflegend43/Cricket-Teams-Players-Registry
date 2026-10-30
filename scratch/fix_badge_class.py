with open('series.js', 'r', encoding='utf-8') as f:
    js = f.read()

js = js.replace("badgeEl.className = 'sv-squad-status-badge ready';", "badgeEl.className = 'sv-squad-status-badge sv-badge-ready';")
js = js.replace("badgeEl.className = 'sv-squad-status-badge partial';", "badgeEl.className = 'sv-squad-status-badge sv-badge-partial';")
js = js.replace("badgeEl.className = 'sv-squad-status-badge empty';", "badgeEl.className = 'sv-squad-status-badge sv-badge-empty';")

with open('series.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(js)

with open('app.css', 'r', encoding='utf-8') as f:
    css = f.read()

css = css.replace(".sv-squad-status-badge.partial", ".sv-squad-status-badge.sv-badge-partial")
css = css.replace(".sv-squad-status-badge.empty", ".sv-squad-status-badge.sv-badge-empty")
css = css.replace(".sv-squad-status-badge.ready", ".sv-squad-status-badge.sv-badge-ready")

with open('app.css', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(css)

print("Fixed badge class collisions in series.js and app.css!")
