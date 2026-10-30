import os

image_exts = {'.png', '.jpg', '.jpeg', '.webp'}
screenshots = []

for dirpath, dirnames, filenames in os.walk('.'):
    dirnames[:] = [d for d in dirnames if d not in ['.git', '.pytest_cache', '__pycache__', 'node_modules']]
    for f in filenames:
        ext = os.path.splitext(f)[1].lower()
        if ext in image_exts:
            full = os.path.normpath(os.path.join(dirpath, f)).replace('\\', '/')
            # check if it's a screenshot vs asset
            if any(k in full.lower() for k in ['shot', 'screen', 'verify', 'round2', 'srs']):
                screenshots.append((full, os.path.getsize(full)))

print(f"Total potential screenshot files found: {len(screenshots)}")
for s, sz in screenshots[:40]:
    print(f"  {s} ({sz:,} bytes)")
