import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recommendation.rl_model import QLearningRecommender


# Initialize Q-learning recommender
food_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
    'datasets', 
    'Indian_Food_Nutrition_Processed.csv'
)
q_table_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
    'recommendation', 
    'q_table.pkl'
)

rl_recommender = None


def get_rl_recommender():
    """Lazy load Q-learning recommender"""
    global rl_recommender
    if rl_recommender is None:
        rl_recommender = QLearningRecommender(
            food_data_path=food_path,
            q_table_path=q_table_path
        )
    return rl_recommender
