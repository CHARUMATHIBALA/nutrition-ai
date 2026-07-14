
import requests
import time

BASE_URL = "http://localhost:5000"

print("Testing GET /")
try:
    response = requests.get(f"{BASE_URL}/", timeout=10)
    print("Status:", response.status_code)
    print("Response:", response.text)
except Exception as e:
    print(f"ERROR: {type(e)} - {e}")
    import traceback
    print(traceback.format_exc())

time.sleep(1)
print("\nTesting GET /api/dashboard (no session)")
try:
    response = requests.get(f"{BASE_URL}/api/dashboard", timeout=10)
    print("Status:", response.status_code)
    print("Response:", response.text)
except Exception as e:
    print(f"ERROR: {type(e)} - {e}")
    import traceback
    print(traceback.format_exc())

