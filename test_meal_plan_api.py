
import requests
import json

BASE_URL = "http://localhost:5000"

# First, let's make a test user and log in
def test_meal_plan():
    session = requests.Session()
    
    print("=== Testing /api/register ===")
    try:
        register = session.post(f"{BASE_URL}/api/register", json={
            "name": "Test User 2",
            "email": "test2@example.com",
            "age": 30,
            "gender": "Female",
            "height": 165,
            "weight": 70,
            "region": "South Indian",
            "food_preference": "Vegetarian",
            "activity_level": "Moderate",
            "budget": "Medium"
        }, timeout=10)
        print("Register status:", register.status_code)
        print("Register response:", json.dumps(register.json(), indent=2))
    except Exception as e:
        print(f"Register failed: {e}")

    print("\n=== Testing /api/login ===")
    try:
        login = session.post(f"{BASE_URL}/api/login", json={"email": "test2@example.com"}, timeout=10)
        print("Login status:", login.status_code)
        print("Login response:", json.dumps(login.json(), indent=2))
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # Now try /api/meal-plan
    print("\n=== Testing /api/meal-plan ===")
    try:
        meal_plan = session.get(f"{BASE_URL}/api/meal-plan", timeout=30)
        print("Meal plan status:", meal_plan.status_code)
        print("Meal plan response:", json.dumps(meal_plan.json(), indent=2))
    except Exception as e:
        print(f"Meal plan failed: {e}")
        import traceback
        print("Stack trace:", traceback.format_exc())

if __name__ == "__main__":
    test_meal_plan()
