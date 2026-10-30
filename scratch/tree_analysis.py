import os

def list_tree(root, max_depth=3):
    tree = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        depth = 0 if rel == '.' else rel.count(os.sep) + 1
        if depth >= max_depth:
            dirnames[:] = []  # Don't recurse further
            continue
        indent = '  ' * depth
        base = os.path.basename(dirpath) if depth > 0 else '.'
        tree.append(f"{indent}[DIR] {base}/ ({rel})")
        subindent = '  ' * (depth + 1)
        for f in sorted(filenames):
            fpath = os.path.join(rel, f) if rel != '.' else f
            tree.append(f"{subindent}{f}")
    return tree

for line in list_tree('.', 3)[:120]:
    print(line)
