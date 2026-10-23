import sys
sys.path.insert(0, r'C:\Users\E-TIME\Cricket Team & Player Registry')
import app
app.DB_PATH = r'C:\Users\E-TIME\pw-tmp\test.db'
app.init_db()
app.app.run(port=5055, debug=False)
