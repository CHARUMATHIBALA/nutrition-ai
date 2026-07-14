"""
Exercise Recommendation Service
Provides exercise recommendations based on disease and severity
"""
from models import Exercise
from local_db import get_db_connection, init_db


class ExerciseRecommender:
    """Exercise recommendation engine"""
    
    def __init__(self):
        """Initialize the exercise recommender"""
        self.exercise_database = {
            'diabetes': {
                'mild': [
                    {
                        'exercise_name': 'Walking',
                        'duration': '30 min',
                        'frequency': '5 days/week',
                        'calories_burned_per_session': 150,
                        'precautions': 'Monitor blood sugar before and after exercise. Carry glucose tablets.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Cycling',
                        'duration': '20 min',
                        'frequency': '3-4 days/week',
                        'calories_burned_per_session': 200,
                        'precautions': 'Check feet for blisters. Stay hydrated.',
                        'image_url': None
                    }
                ],
                'moderate': [
                    {
                        'exercise_name': 'Brisk Walking',
                        'duration': '45 min',
                        'frequency': '5 days/week',
                        'calories_burned_per_session': 250,
                        'precautions': 'Monitor blood sugar levels. Wear proper footwear.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Cycling',
                        'duration': '30 min',
                        'frequency': '4-5 days/week',
                        'calories_burned_per_session': 300,
                        'precautions': 'Check blood sugar before exercise. Avoid high-intensity intervals.',
                        'image_url': None
                    }
                ],
                'severe': [
                    {
                        'exercise_name': 'Light Walking',
                        'duration': '15-20 min',
                        'frequency': '3 days/week',
                        'calories_burned_per_session': 100,
                        'precautions': 'Doctor approval required. Monitor blood sugar closely. Stop if feeling dizzy.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Doctor Approval Required',
                        'duration': 'Consult Doctor',
                        'frequency': 'As prescribed',
                        'calories_burned_per_session': 0,
                        'precautions': 'Must consult healthcare provider before starting any exercise program.',
                        'image_url': None
                    }
                ]
            },
            'hypertension': {
                'mild': [
                    {
                        'exercise_name': 'Yoga',
                        'duration': '30 min',
                        'frequency': '4-5 days/week',
                        'calories_burned_per_session': 120,
                        'precautions': 'Avoid inverted poses. Monitor blood pressure.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Walking',
                        'duration': '30 min',
                        'frequency': '5 days/week',
                        'calories_burned_per_session': 150,
                        'precautions': 'Start slowly. Avoid sudden intensity changes.',
                        'image_url': None
                    }
                ],
                'moderate': [
                    {
                        'exercise_name': 'Yoga',
                        'duration': '45 min',
                        'frequency': '4-5 days/week',
                        'calories_burned_per_session': 180,
                        'precautions': 'Avoid head-down positions. Focus on breathing exercises.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Stretching',
                        'duration': '20 min',
                        'frequency': 'Daily',
                        'calories_burned_per_session': 80,
                        'precautions': 'Move slowly. Hold positions gently.',
                        'image_url': None
                    }
                ],
                'severe': [
                    {
                        'exercise_name': 'Deep Breathing',
                        'duration': '10-15 min',
                        'frequency': 'Twice daily',
                        'calories_burned_per_session': 30,
                        'precautions': 'Sit comfortably. Avoid holding breath. Monitor blood pressure.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Light Yoga',
                        'duration': '15-20 min',
                        'frequency': '3 days/week',
                        'calories_burned_per_session': 60,
                        'precautions': 'Only gentle stretches. No inverted poses. Doctor supervision recommended.',
                        'image_url': None
                    }
                ]
            },
            'obesity': {
                'mild': [
                    {
                        'exercise_name': 'Walking',
                        'duration': '30 min',
                        'frequency': '5 days/week',
                        'calories_burned_per_session': 150,
                        'precautions': 'Wear supportive shoes. Start at comfortable pace.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Cycling',
                        'duration': '20 min',
                        'frequency': '3-4 days/week',
                        'calories_burned_per_session': 200,
                        'precautions': 'Adjust seat height properly. Stay hydrated.',
                        'image_url': None
                    }
                ],
                'moderate': [
                    {
                        'exercise_name': 'Cardio',
                        'duration': '30-40 min',
                        'frequency': '4-5 days/week',
                        'calories_burned_per_session': 350,
                        'precautions': 'Monitor heart rate. Stay within target zone. Build intensity gradually.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Swimming',
                        'duration': '30 min',
                        'frequency': '3-4 days/week',
                        'calories_burned_per_session': 300,
                        'precautions': 'Warm up before swimming. Use proper technique.',
                        'image_url': None
                    }
                ],
                'severe': [
                    {
                        'exercise_name': 'Walking',
                        'duration': '20 min',
                        'frequency': '3 days/week',
                        'calories_burned_per_session': 100,
                        'precautions': 'Short sessions. Use walking aid if needed. Monitor joint pain.',
                        'image_url': None
                    },
                    {
                        'exercise_name': 'Water Exercises',
                        'duration': '20-30 min',
                        'frequency': '3 days/week',
                        'calories_burned_per_session': 150,
                        'precautions': 'Pool temperature should be comfortable. Use flotation devices if needed.',
                        'image_url': None
                    }
                ]
            }
        }
    
    def initialize_database(self):
        """Initialize exercise database with default exercises"""
        init_db()
        
        # Check if exercises already exist
        existing_exercises = Exercise.get_all()
        if existing_exercises:
            print(f"Exercise database already contains {len(existing_exercises)} exercises.")
            return
        
        # Populate database with default exercises
        for disease, severities in self.exercise_database.items():
            for severity, exercises in severities.items():
                for exercise_data in exercises:
                    exercise = Exercise(
                        disease=disease,
                        severity=severity,
                        **exercise_data
                    )
                    exercise.save()
        
        print("Exercise database initialized with default exercises.")
    
    def recommend_exercises(self, disease, severity, user_id=None):
        """
        Get exercise recommendations based on disease and severity
        
        Args:
            disease: Disease type (diabetes, hypertension, obesity)
            severity: Severity level (mild, moderate, severe)
            user_id: Optional user ID for personalized recommendations
        
        Returns:
            List of Exercise objects
        """
        # Normalize inputs
        disease = disease.lower() if disease else 'diabetes'
        severity = severity.lower() if severity else 'mild'
        
        # Get exercises from database
        exercises = Exercise.get_by_disease_severity(disease, severity)
        
        # If no exercises found in database, try to initialize
        if not exercises:
            self.initialize_database()
            exercises = Exercise.get_by_disease_severity(disease, severity)
        
        return exercises
    
    def get_all_diseases(self):
        """Get all available diseases"""
        return list(self.exercise_database.keys())
    
    def get_severities_for_disease(self, disease):
        """Get available severity levels for a disease"""
        disease = disease.lower() if disease else None
        if disease in self.exercise_database:
            return list(self.exercise_database[disease].keys())
        return ['mild', 'moderate', 'severe']


# Global recommender instance
exercise_recommender = None


def get_exercise_recommender():
    """Get or create the exercise recommender instance"""
    global exercise_recommender
    if exercise_recommender is None:
        exercise_recommender = ExerciseRecommender()
    return exercise_recommender


if __name__ == "__main__":
    # Test the exercise recommender
    recommender = ExerciseRecommender()
    
    # Initialize database
    recommender.initialize_database()
    
    # Test recommendations
    print("\n=== Diabetes - Mild ===")
    exercises = recommender.recommend_exercises('diabetes', 'mild')
    for ex in exercises:
        print(f"- {ex.exercise_name}: {ex.duration} ({ex.frequency})")
    
    print("\n=== Hypertension - Moderate ===")
    exercises = recommender.recommend_exercises('hypertension', 'moderate')
    for ex in exercises:
        print(f"- {ex.exercise_name}: {ex.duration} ({ex.frequency})")
    
    print("\n=== Obesity - Severe ===")
    exercises = recommender.recommend_exercises('obesity', 'severe')
    for ex in exercises:
        print(f"- {ex.exercise_name}: {ex.duration} ({ex.frequency})")
