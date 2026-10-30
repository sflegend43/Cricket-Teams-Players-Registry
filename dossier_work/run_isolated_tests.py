import os
import shutil
import subprocess

PROJECT_COPY = os.path.join("dossier_work", "project_copy")
os.makedirs(PROJECT_COPY, exist_ok=True)

# Copy minimal files needed for tests
files_to_copy = [
    "app.py", "rbac.py", "migrations.py", "media.py", "requirements.txt"
]
for f in files_to_copy:
    shutil.copy2(f, os.path.join(PROJECT_COPY, f))

# Copy tests folder
dst_tests = os.path.join(PROJECT_COPY, "tests")
if os.path.exists(dst_tests):
    shutil.rmtree(dst_tests)
shutil.copytree("tests", dst_tests)

# Copy database to project copy
shutil.copy2("dossier_work/db_copy.sqlite", os.path.join(PROJECT_COPY, "cricket_stats.db"))

print("Project copied to dossier_work/project_copy. Now executing pytest inside project_copy...")

# Run pytest inside dossier_work/project_copy
cmd = ["pytest", "tests/test_rbac_constraints.py", "-v"]
res = subprocess.run(cmd, cwd=PROJECT_COPY, capture_output=True, text=True)

print("Return code:", res.returncode)
print("STDOUT:\n", res.stdout)
print("STDERR:\n", res.stderr)

with open("dossier_work/pytest_results.txt", "w", encoding="utf-8") as f:
    f.write(f"Return code: {res.returncode}\n")
    f.write("STDOUT:\n" + res.stdout + "\n")
    f.write("STDERR:\n" + res.stderr + "\n")

print("Saved dossier_work/pytest_results.txt")
