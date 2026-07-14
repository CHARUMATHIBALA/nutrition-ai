
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from recommendation.recommendation import HybridRecommendationSystem
from backend.meal_plan_service import generate_meal_plan

import logging
logging.basicConfig(level=logging.INFO)

csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datasets/cleaned_dataset.csv')
print("Creating HybridRecommendationSystem...")
rec = HybridRecommendationSystem(csv_path)
print("Calling generate_meal_plan...")
try:
    plan = generate_meal_plan(
        rec, 
        disease='diabetes', 
        severity='mild', 
        daily_calories=1600, 
        user_id=1
    )
    print("SUCCESS: Meal plan generated!")
    print(f"Disease: {plan.get('disease')}")
    print(f"Number of days: {len(plan.get('days', []))}")
except Exception as e:
    print("ERROR:")
    print(f"Type: {type(e)}")
    print(f"Message: {e}")
    import traceback
    print(traceback.format_exc())
