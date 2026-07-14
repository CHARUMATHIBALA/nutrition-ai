
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.models import User
from backend.exercise_recommender import get_exercise_rec

# Get test user
user = None
with open(os.path.join(os.path.dirname(__file__), 'backend', 'nutrition.db'), 'a'):  # Touch to ensure it exists
    pass
users = [User.get_by_id(i) for i in range(1, 10)]
for u in users:
    if u:
        user = u
        break
print('Test user:', user)
if user:
    ex_rec = get_exercise_rec()
    exercises = ex_rec.recommend_exercises(user.disease or 'diabetes', user.disease_severity or 'moderate', user.id)
    print('Exercises:', exercises)
