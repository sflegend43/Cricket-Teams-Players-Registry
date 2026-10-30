import sys, os
sys.path.insert(0, os.path.abspath('.'))
from app import app
from flask import request

@app.before_request
def debug_ep():
    if request.path.startswith('/api/nonexistent'):
        print("DEBUG EP:", repr(request.endpoint))

with app.test_client() as c:
    res = c.get('/api/nonexistent_endpoint_xyz')
    print("STATUS:", res.status_code, res.get_json())
