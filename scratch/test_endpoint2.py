import sys, os
sys.path.insert(0, os.path.abspath('.'))
from app import app
from flask import request

with app.test_request_context('/api/nonexistent_endpoint_xyz'):
    app.preprocess_request()
    print("MATCHED RULE:", request.url_rule)
    print("ENDPOINT:", repr(request.endpoint))
