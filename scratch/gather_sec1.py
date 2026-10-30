import sys
import os
import sqlite3
import subprocess

print("=== Python & SQLite ===")
print("Python version:", sys.version)
print("SQLite version:", sqlite3.sqlite_version)

try:
    import flask
    print("Flask:", flask.__version__)
except Exception as e:
    print("Flask:", e)

try:
    import werkzeug
    print("Werkzeug:", werkzeug.__version__)
except Exception as e:
    print("Werkzeug:", e)

try:
    import pytest
    print("pytest:", pytest.__version__)
except Exception as e:
    print("pytest:", e)

try:
    import playwright
    print("Playwright:", playwright.__version__)
except Exception as e:
    print("Playwright:", e)

try:
    import PIL
    print("PIL/Pillow:", PIL.__version__)
except Exception as e:
    print("PIL/Pillow:", e)

print("\n=== requirements.txt ===")
if os.path.exists('requirements.txt'):
    print(open('requirements.txt').read())
else:
    print("requirements.txt NOT FOUND")

print("\n=== Start_App.bat ===")
if os.path.exists('Start_App.bat'):
    print(open('Start_App.bat').read())
else:
    print("Start_App.bat NOT FOUND")
