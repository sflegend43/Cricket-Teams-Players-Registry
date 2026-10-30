with open('app.css', 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f, 1):
        if 'squad-modal-footer' in l or 'footer-summary' in l:
            print(f"{idx}: {l.strip()[:100]}")
