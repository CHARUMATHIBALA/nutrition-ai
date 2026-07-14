
import requests
import json
import time

BASE_URL = "http://localhost:5000"

def main():
    print("=== Step 1: Create session ===")
    session = requests.Session()

    print("=== Step 2: Log in as test2@example.com ===")
    login_res = session.post(
        f"{BASE_URL}/api/login",
        json={"email": "test2@example.com"},
        timeout=30
    )
    print(f"Login status: {login_res.status_code}")
    print("Login response:", json.dumps(login_res.json(), indent=2))

    print("\n=== Step 3: Test /api/user to confirm login ===")
    user_res = session.get(
        f"{BASE_URL}/api/user",
        timeout=30
    )
    print(f"User status: {user_res.status_code}")
    print("User response:", json.dumps(user_res.json(), indent=2))

    print("\n=== Step 4: Call /api/meal-plan (timeout 300s) ===")
    t0 = time.time()
    try:
        meal_res = session.get(
            f"{BASE_URL}/api/meal-plan",
            timeout=300  # 5 minutes
        )
        t1 = time.time()
        print(f"Meal plan status: {meal_res.status_code}")
        print("Meal plan response:", json.dumps(meal_res.json(), indent=2))
        print(f"Took {t1 - t0:.2f}s")
    except Exception as e:
        print(f"ERROR: {type(e)} - {e}")
        import traceback
        print(traceback.format_exc())


if __name__ == "__main__":
    main()

