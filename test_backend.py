
import requests

try:
    print("Testing backend...")
    response = requests.get("http://localhost:5000/", timeout=5)
    print("Backend status:", response.status_code)
    print("Backend response:", response.json())
except Exception as e:
    print("Backend test failed:", e)
