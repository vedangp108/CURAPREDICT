import urllib.request
import json

data = json.dumps({"radius": 17.99, "texture": 10.38, "perimeter": 122.8, "area": 1001.0, "smoothness": 0.1184}).encode('utf-8')
req = urllib.request.Request("http://localhost:8000/api/predict/", data=data, headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req) as response:
        print("Success:", response.read().decode('utf-8'))
except Exception as e:
    print("Error:", str(e))
