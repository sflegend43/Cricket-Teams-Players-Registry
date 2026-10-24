import urllib.request
import json

req = urllib.request.Request(
    'http://127.0.0.1:5001/api/login',
    data=json.dumps({'email': 'admin@cricket.com', 'password': 'admin123'}).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        print("LOGIN RESPONSE:")
        print(json.dumps(data, indent=2))
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code, e.read().decode('utf-8'))
