
import requests
import json
import time

BASE_URL = "http://localhost:5000"

def main():
    session = requests.Session()
    
    print("=== Logging in as test2@example.com ===")
    login_res = session.post(
        f"{BASE_URL}/api/login",
        json={"email": "test2@example.com"},
        timeout=30
    )
    print("Login status:", login_res.status_code)
    print("Login response:", json.dumps(login_res.json(), indent=2))

    print("\n=== Fetching meal plan ===")
    t0 = time.time()
    meal_res = session.get(
        f"{BASE_URL}/api/meal-plan",
        timeout=120  # Give it plenty of time first run
    )
    t1 = time.time()
    print("Meal plan status:", meal_res.status_code)
    print("Meal plan response:", json.dumps(meal_res.json(), indent=2))
    print(f"Meal plan took {t1 - t0:.2f}s")

if __name__ == "__main__":
    main()

