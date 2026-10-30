import glob

files = ['app.py', 'rbac.py', 'migrations.py', 'media.py', 'app.css']
files += sorted(glob.glob('*.js'))
files += sorted(glob.glob('*.html'))

for f in files:
    try:
        count = len(open(f, 'r', encoding='utf-8').readlines())
        print(f"{count:5d}  {f}")
    except Exception as e:
        print(f"Error {f}: {e}")
