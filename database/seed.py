"""
Seeding script for default Exercises and Diseases lookup registry.

Populates MySQL database tables with standard exercise regimes and precautions 
for various diseases (diabetes, hypertension, obesity, etc.) and severity classes.

Author: Antigravity AI
Date: July 2026
"""

import os
import sys
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db_session, Disease, ExerciseLibrary

logger = logging.getLogger(__name__)

# Default exercise database matching existing code specifications
DEFAULT_EXERCISES = {
    'diabetes': {
        'mild': [
            {
                'exercise_name': 'Walking',
                'duration': '30 min',
                'frequency': '5 days/week',
                'calories_burned_per_session': 150.0,
                'precautions': 'Monitor blood sugar before and after exercise. Carry glucose tablets.',
                'image_url': None
            },
            {
                'exercise_name': 'Cycling',
                'duration': '20 min',
                'frequency': '3-4 days/week',
                'calories_burned_per_session': 200.0,
                'precautions': 'Check feet for blisters. Stay hydrated.',
                'image_url': None
            }
        ],
        'moderate': [
            {
                'exercise_name': 'Brisk Walking',
                'duration': '45 min',
                'frequency': '5 days/week',
                'calories_burned_per_session': 250.0,
                'precautions': 'Monitor blood sugar levels. Wear proper footwear.',
                'image_url': None
            },
            {
                'exercise_name': 'Cycling',
                'duration': '30 min',
                'frequency': '4-5 days/week',
                'calories_burned_per_session': 300.0,
                'precautions': 'Check blood sugar before exercise. Avoid high-intensity intervals.',
                'image_url': None
            }
        ],
        'severe': [
            {
                'exercise_name': 'Light Walking',
                'duration': '15-20 min',
                'frequency': '3 days/week',
                'calories_burned_per_session': 100.0,
                'precautions': 'Doctor approval required. Monitor blood sugar closely. Stop if feeling dizzy.',
                'image_url': None
            },
            {
                'exercise_name': 'Doctor Approval Required',
                'duration': 'Consult Doctor',
                'frequency': 'As prescribed',
                'calories_burned_per_session': 0.0,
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
                'calories_burned_per_session': 120.0,
                'precautions': 'Avoid inverted poses. Monitor blood pressure.',
                'image_url': None
            },
            {
                'exercise_name': 'Walking',
                'duration': '30 min',
                'frequency': '5 days/week',
                'calories_burned_per_session': 150.0,
                'precautions': 'Start slowly. Avoid sudden intensity changes.',
                'image_url': None
            }
        ],
        'moderate': [
            {
                'exercise_name': 'Yoga',
                'duration': '45 min',
                'frequency': '4-5 days/week',
                'calories_burned_per_session': 180.0,
                'precautions': 'Avoid head-down positions. Focus on breathing exercises.',
                'image_url': None
            },
            {
                'exercise_name': 'Stretching',
                'duration': '20 min',
                'frequency': 'Daily',
                'calories_burned_per_session': 80.0,
                'precautions': 'Move slowly. Hold positions gently.',
                'image_url': None
            }
        ],
        'severe': [
            {
                'exercise_name': 'Deep Breathing',
                'duration': '10-15 min',
                'frequency': 'Twice daily',
                'calories_burned_per_session': 30.0,
                'precautions': 'Sit comfortably. Avoid holding breath. Monitor blood pressure.',
                'image_url': None
            },
            {
                'exercise_name': 'Light Yoga',
                'duration': '15-20 min',
                'frequency': '3 days/week',
                'calories_burned_per_session': 60.0,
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
                'calories_burned_per_session': 150.0,
                'precautions': 'Wear supportive shoes. Start at comfortable pace.',
                'image_url': None
            },
            {
                'exercise_name': 'Cycling',
                'duration': '20 min',
                'frequency': '3-4 days/week',
                'calories_burned_per_session': 200.0,
                'precautions': 'Adjust seat height properly. Stay hydrated.',
                'image_url': None
            }
        ],
        'moderate': [
            {
                'exercise_name': 'Cardio',
                'duration': '30-40 min',
                'frequency': '4-5 days/week',
                'calories_burned_per_session': 350.0,
                'precautions': 'Monitor heart rate. Stay within target zone. Build intensity gradually.',
                'image_url': None
            },
            {
                'exercise_name': 'Swimming',
                'duration': '30 min',
                'frequency': '3-4 days/week',
                'calories_burned_per_session': 300.0,
                'precautions': 'Warm up before swimming. Use proper technique.',
                'image_url': None
            }
        ],
        'severe': [
            {
                'exercise_name': 'Walking',
                'duration': '20 min',
                'frequency': '3 days/week',
                'calories_burned_per_session': 100.0,
                'precautions': 'Short sessions. Use walking aid if needed. Monitor joint pain.',
                'image_url': None
            },
            {
                'exercise_name': 'Water Exercises',
                'duration': '20-30 min',
                'frequency': '3 days/week',
                'calories_burned_per_session': 150.0,
                'precautions': 'Pool temperature should be comfortable. Use flotation devices if needed.',
                'image_url': None
            }
        ]
    }
}


def seed_exercise_library():
    """Seeds default exercises mapped to matching disease lookup tables in MySQL"""
    logger.info("Initializing Exercise Library seeding...")
    
    with get_db_session() as session:
        # Clear existing exercises to prevent duplicates
        session.query(ExerciseLibrary).delete()
        session.commit()
        logger.info("Cleared existing records in exercise_library table.")

        exercise_count = 0
        for disease_name, severities in DEFAULT_EXERCISES.items():
            # Find the corresponding disease record
            disease_record = session.query(Disease).filter_by(disease_name=disease_name).first()
            if not disease_record:
                # If disease doesn't exist yet, create it
                disease_record = Disease(disease_name=disease_name, description=f"{disease_name.capitalize()} disease profile")
                session.add(disease_record)
                session.flush()

            for severity, exercises in severities.items():
                for ex_data in exercises:
                    exercise = ExerciseLibrary(
                        disease_id=disease_record.id,
                        severity=severity,
                        exercise_name=ex_data['exercise_name'],
                        duration=ex_data['duration'],
                        frequency=ex_data['frequency'],
                        calories_burned_per_session=ex_data['calories_burned_per_session'],
                        precautions=ex_data['precautions'],
                        image_url=ex_data['image_url']
                    )
                    session.add(exercise)
                    exercise_count += 1
                    
        session.commit()
        logger.info(f"Successfully seeded {exercise_count} exercises into exercise_library.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed_exercise_library()
