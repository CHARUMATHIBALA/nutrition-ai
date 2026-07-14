
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import get_recommender
from backend.meal_plan_service import generate_meal_plan

print("Loading recommender...")
rec = get_recommender()
print("Calling generate_meal_plan...")

plan = generate_meal_plan(
    rec,
    disease="diabetes",
    severity="mild",
    daily_calories=1701,
    user_id=3,
    food_preference="Vegetarian",
    region="South Indian",
    goal="weight_loss"
)

print("First day first meal name:", plan['days'][0]['meals'][0]['name'])
print("First day meals:")
for m in plan['days'][0]['meals']:
    print("  ", m['name'])
