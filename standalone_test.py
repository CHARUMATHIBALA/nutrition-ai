
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import get_recommender
from backend.meal_plan_service import generate_meal_plan

print("=== Starting standalone test ===")
print("Calling get_recommender()")
rec = get_recommender()
print("get_recommender() done")

print("Calling generate_meal_plan()")
plan = generate_meal_plan(
    rec, disease="diabetes", severity="mild", daily_calories=1650,
    food_preference="Vegetarian", region="South Indian"
)
print("generate_meal_plan() done")
print(f"Generated plan: {len(plan.get('days', []))} days")
print("Test successful!")

