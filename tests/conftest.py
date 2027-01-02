import os
import shutil
import tempfile
import atexit

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Run every test against a temporary copy of the database so the live data is never changed.
if not os.environ.get('DB_PATH'):
    _src = os.path.join(BASE_DIR, 'cricket_stats.db')
    _tmp_dir = tempfile.mkdtemp(prefix='cricket-test-db-')
    _dst = os.path.join(_tmp_dir, 'cricket_stats.db')
    shutil.copy2(_src, _dst)
    os.environ['DB_PATH'] = _dst
    atexit.register(lambda: shutil.rmtree(_tmp_dir, ignore_errors=True))
