import urllib.request
import json

url = "http://127.0.0.1:5000/onboarding/submit_listening_test/2"
headers = {"Content-Type": "application/json"}
data = {"answers": [{"correct": True}]}

try:
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode('utf-8'))
        print("Status Code:", response.getcode())
        print("Response:", json.dumps(result, indent=2))
except Exception as e:
    print(f"Error: {e}")