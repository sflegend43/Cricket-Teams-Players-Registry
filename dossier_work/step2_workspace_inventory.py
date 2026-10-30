import os
import hashlib
import json

ROOT = "."
inventory = []

def get_sha256_short(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()[:12]
    except Exception as e:
        return f"ERR:{e}"

def count_lines(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except Exception:
        return 0

# Scan root and subdirectories
for dirpath, dirnames, filenames in os.walk(ROOT):
    # Prune heavy / irrelevant folders in-place
    dirnames[:] = [d for d in dirnames if d not in [".git", ".pytest_cache", "__pycache__", "node_modules"]]
    
    rel_dir = os.path.relpath(dirpath, ROOT)
    
    for f in filenames:
        rel_path = os.path.normpath(os.path.join(rel_dir, f))
        full_path = os.path.join(dirpath, f)
        size = os.path.getsize(full_path)
        lines = count_lines(full_path) if f.endswith(('.py', '.html', '.js', '.css', '.md', '.bat', '.txt', '.json', '.jsonc')) else 0
        sha12 = get_sha256_short(full_path)
        
        # Classification logic
        classification = "UNKNOWN"
        top_folder = rel_path.split(os.sep)[0] if os.sep in rel_path else ""
        
        if top_folder in ["tests"]:
            classification = "TEST"
        elif top_folder in ["scratch", "verification", "_verify", ".agents", "dossier_work"]:
            classification = "TOOLING"
        elif top_folder in [
            "console", "Create Series", "Dash Board", "Data Seed", "New folder",
            "new page", "Player Card", "Player Page", "Player select", "Players Pics",
            "series page", "series squad", "Team Directory", "SRS Report", "srs_analysis",
            "backups", "components", "lib", "login update", "node_modules"
        ]:
            classification = "LEGACY/UNUSED"
        elif rel_path in [
            "patch_all.py", "phase12.py", "reset_db.py", "undo.py", "print_schema.py",
            "style.css", "seed_data.py", "seed_players.py", "parallax.js", "transitions.js"
        ]:
            classification = "LEGACY/UNUSED"
        elif rel_path in [
            "app.py", "rbac.py", "migrations.py", "media.py", "requirements.txt",
            "Start_App.bat", "cricket_stats.db", "AGENTS.md", "app.css", "navbar.css",
            "auth.js", "navbar.js", "shell.js", "index.html", "landing.html",
            "login.html", "signup.html", "register-manager.html", "teams.html",
            "roster.html", "players.html", "series.html", "admin.html", "profile.html",
            "teams.js", "roster.js", "players.js", "series.js", "signup.js"
        ] or top_folder == "images":
            classification = "ACTIVE"
        elif f.endswith(".md"):
            classification = "DOC"
        
        inventory.append({
            "path": rel_path.replace("\\", "/"),
            "size": size,
            "lines": lines,
            "sha12": sha12,
            "classification": classification
        })

with open("dossier_work/workspace_inventory.json", "w", encoding="utf-8") as f:
    json.dump(inventory, f, indent=2)

print(f"Total files cataloged: {len(inventory)}")
counts = {}
for i in inventory:
    counts[i["classification"]] = counts.get(i["classification"], 0) + 1
print("Counts by classification:", counts)
