
import requests
import json

session = requests.Session()
base_url = "http://localhost:5000"
print("=" * 50)
print("Testing all key endpoints")
print("=" * 50)

# Test register (create new user)
print("\n1. Testing /api/register...")
register_data = {
    "name": "Test User 4",
    "email": "test4@example.com",
    "age": 32,
    "gender": "Female",
    "height": 160,
    "weight": 58,
    "activity_level": "Moderate",
    "sleep_hours": "7-8",
    "disease": "diabetes",
    "disease_severity": "mild",
    "medical_conditions": "",
    "food_preference": "Vegetarian",
    "cuisine_preference": "South Indian",
    "budget": "Medium",
    "goal_type": "weight_loss",
    "target_weight_loss": 4,
}
register_resp = session.post(f"{base_url}/api/register", json=register_data)
print(f"   Status: {register_resp.status_code}")
user = None
if register_resp.status_code == 200:
    print("   [OK] Success")
    user = register_resp.json()["user"]
    print(f"   User ID: {user['id']}")
else:
    print(f"   [FAIL] Failed: {register_resp.text}")

print("\n2. Testing /api/user...")
user_resp = session.get(f"{base_url}/api/user")
print(f"   Status: {user_resp.status_code}")
if user_resp.status_code == 200:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {user_resp.text}")

print("\n3. Testing /api/weekly-exercise...")
exercise_resp = session.get(f"{base_url}/api/weekly-exercise")
print(f"   Status: {exercise_resp.status_code}")
if exercise_resp.status_code == 200 and exercise_resp.json()["success"]:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {exercise_resp.text}")

print("\n4. Testing /api/meal-plan...")
meal_resp = session.get(f"{base_url}/api/meal-plan")
print(f"   Status: {meal_resp.status_code}")
if meal_resp.status_code == 200 and meal_resp.json()["success"]:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {meal_resp.text}")

print("\n5. Testing /api/dashboard...")
dashboard_resp = session.get(f"{base_url}/api/dashboard")
print(f"   Status: {dashboard_resp.status_code}")
if dashboard_resp.status_code == 200:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {dashboard_resp.text}")

print("\n6. Testing /api/weight-history...")
weight_resp = session.get(f"{base_url}/api/weight-history")
print(f"   Status: {weight_resp.status_code}")
if weight_resp.status_code == 200:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {weight_resp.text}")

print("\n7. Testing /api/goals...")
goals_resp = session.get(f"{base_url}/api/goals")
print(f"   Status: {goals_resp.status_code}")
if goals_resp.status_code == 200:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {goals_resp.text}")

print("\n8. Testing /api/admin_dashboard...")
admin_resp = session.get(f"{base_url}/api/admin_dashboard")
print(f"   Status: {admin_resp.status_code}")
if admin_resp.status_code == 200 and admin_resp.json()["success"]:
    print("   [OK] Success")
else:
    print(f"   [FAIL] Failed: {admin_resp.text}")

print("\n" + "=" * 50)
print("All tests complete!")
print("=" * 50)
