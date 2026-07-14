
import requests
import json

BASE_URL = "http://localhost:5000"

def main():
    session = requests.Session()
    print("=== Registering test2@example.com ===")
    reg_res = session.post(
        f"{BASE_URL}/api/register",
        json={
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
        },
        timeout=30
    )
    print("Register status:", reg_res.status_code)
    print("Register response:", json.dumps(reg_res.json(), indent=2))

if __name__ == "__main__":
    main()

