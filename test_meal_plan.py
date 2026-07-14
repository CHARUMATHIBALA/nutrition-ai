
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.meal_plan_service import generate_meal_plan
from recommendation.recommendation import HybridRecommendationSystem

csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datasets/cleaned_dataset.csv')
print("CSV Path:", csv_path)

try:
    rec = HybridRecommendationSystem(csv_path)
    print("Recommender created successfully!")
    plan = generate_meal_plan(
        rec, disease='diabetes', severity='mild', daily_calories=1600, user_id=1
    )
    print("Meal plan generated successfully!")
    print("Plan:", plan)
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    print("Stack trace:", traceback.format_exc())

