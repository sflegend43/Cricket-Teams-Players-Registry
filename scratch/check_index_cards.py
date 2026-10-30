import re, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('index.html', 'r', encoding='utf-8') as f:
    text = f.read()

print("=== Cards in index.html ===")
cards = re.findall(r'<div[^>]*class="[^"]*kpi-card[^"]*"[^>]*>.*?</div>\s*</div>', text, re.DOTALL)
if not cards:
    cards = re.findall(r'<div[^>]*class="[^"]*stat-card[^"]*"[^>]*>.*?</div>', text, re.DOTALL)
for c in cards:
    print(re.sub(r'<[^>]+>', ' ', c).strip())

print("\n=== Quick Actions in index.html ===")
actions = re.findall(r'<a[^>]*class="[^"]*(?:action-card|quick-action|btn)[^"]*"[^>]*>.*?</a>', text, re.DOTALL)
for a in actions:
    href = re.search(r'href="([^"]+)"', a).group(1)
    label = re.sub(r'<[^>]+>', ' ', a).strip()
    print(f"Target: {href} | Label: {label}")
