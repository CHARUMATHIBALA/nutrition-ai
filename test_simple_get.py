
import requests
import json

BASE_URL = "http://localhost:5000"

print("Calling GET / ...")
res = requests.get(BASE_URL, timeout=10)
print("Status code:", res.status_code)
print("Response:", json.dumps(res.json(), indent=2))

