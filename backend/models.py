"""
User and Clinical database models rewritten to use SQLAlchemy and MySQL.
Maintains exact API signatures and behaviors for backward compatibility with Flask backend.

Author: Antigravity AI
Date: July 2026
"""

import os
import sys
import logging
from datetime import datetime, date
from typing import List, Dict, Any, Optional

# Add project root to path for database imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import (
    get_db_session, 
    User as SQLUser, 
    WeightHistory as SQLWeightHistory, 
    HealthGoal as SQLHealthGoal, 
    ExerciseLibrary as SQLExercise,
    Disease as SQLDisease
)

logger = logging.getLogger(__name__)


def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    """Calculate BMI from height (cm) and weight (kg)"""
    if not height_cm or not weight_kg:
        return 0.0
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2)


def get_bmi_category(bmi: float) -> str:
    """Get BMI category based on BMI value"""
    if not bmi:
        return "Unknown"
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 25:
        return "Normal"
    elif 25 <= bmi < 30:
        return "Overweight"
    else:
        return "Obese"


class User:
    """User model for profile management backed by MySQL/SQLAlchemy"""
    
    def __init__(self, id=None, name=None, age=None, gender=None, height=None, 
                 weight=None, bmi=None, region=None, food_preference=None, 
                 activity_level=None, meal_timing=None, allergies=None, budget=None,
                 email=None, disease=None, disease_severity=None, medical_conditions=None,
                 sleep_hours=None, goal_type=None, target_weight_loss=None,
                 cuisine_preference=None, profile_complete=0,
                 created_at=None, updated_at=None,
                 phone_number=None, disease_duration=None, smoking_status=None,
                 alcohol_consumption=None, state=None, city=None,
                 allergy_milk=False, allergy_nuts=False, allergy_seafood=False,
                 allergy_egg=False, allergy_gluten=False,
                 goal_weight_loss=False, goal_weight_gain=False, goal_maintain_weight=False,
                 goal_muscle_gain=False, goal_reduce_sugar=False, goal_reduce_cholesterol=False,
                 goal_improve_kidney_health=False):
        self.id = id
        self.name = name
        self.age = age
        self.gender = gender
        self.height = height
        self.weight = weight
        self.bmi = bmi
        self.region = region
        self.food_preference = food_preference
        self.activity_level = activity_level
        self.meal_timing = meal_timing
        self.allergies = allergies
        self.budget = budget
        self.email = email
        self.disease = disease
        self.disease_severity = disease_severity
        self.medical_conditions = medical_conditions
        self.sleep_hours = sleep_hours
        self.goal_type = goal_type
        self.target_weight_loss = target_weight_loss
        self.cuisine_preference = cuisine_preference
        self.profile_complete = profile_complete
        self.created_at = created_at
        self.updated_at = updated_at
        # New health fields
        self.phone_number = phone_number
        self.disease_duration = disease_duration
        self.smoking_status = smoking_status
        self.alcohol_consumption = alcohol_consumption
        self.state = state
        self.city = city
        self.allergy_milk = allergy_milk
        self.allergy_nuts = allergy_nuts
        self.allergy_seafood = allergy_seafood
        self.allergy_egg = allergy_egg
        self.allergy_gluten = allergy_gluten
        self.goal_weight_loss = goal_weight_loss
        self.goal_weight_gain = goal_weight_gain
        self.goal_maintain_weight = goal_maintain_weight
        self.goal_muscle_gain = goal_muscle_gain
        self.goal_reduce_sugar = goal_reduce_sugar
        self.goal_reduce_cholesterol = goal_reduce_cholesterol
        self.goal_improve_kidney_health = goal_improve_kidney_health

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create User instance from dictionary"""
        return cls(
            id=data.get('id'),
            name=data.get('name'),
            age=data.get('age'),
            gender=data.get('gender'),
            height=data.get('height'),
            weight=data.get('weight'),
            bmi=data.get('bmi'),
            region=data.get('region'),
            food_preference=data.get('food_preference'),
            activity_level=data.get('activity_level'),
            meal_timing=data.get('meal_timing'),
            allergies=data.get('allergies'),
            budget=data.get('budget'),
            email=data.get('email'),
            disease=data.get('disease'),
            disease_severity=data.get('disease_severity'),
            medical_conditions=data.get('medical_conditions'),
            sleep_hours=data.get('sleep_hours'),
            goal_type=data.get('goal_type'),
            target_weight_loss=data.get('target_weight_loss'),
            cuisine_preference=data.get('cuisine_preference'),
            profile_complete=data.get('profile_complete', 0),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at'),
            # New health fields
            phone_number=data.get('phone_number'),
            disease_duration=data.get('disease_duration'),
            smoking_status=data.get('smoking_status'),
            alcohol_consumption=data.get('alcohol_consumption'),
            state=data.get('state'),
            city=data.get('city'),
            allergy_milk=data.get('allergy_milk', False),
            allergy_nuts=data.get('allergy_nuts', False),
            allergy_seafood=data.get('allergy_seafood', False),
            allergy_egg=data.get('allergy_egg', False),
            allergy_gluten=data.get('allergy_gluten', False),
            goal_weight_loss=data.get('goal_weight_loss', False),
            goal_weight_gain=data.get('goal_weight_gain', False),
            goal_maintain_weight=data.get('goal_maintain_weight', False),
            goal_muscle_gain=data.get('goal_muscle_gain', False),
            goal_reduce_sugar=data.get('goal_reduce_sugar', False),
            goal_reduce_cholesterol=data.get('goal_reduce_cholesterol', False),
            goal_improve_kidney_health=data.get('goal_improve_kidney_health', False),
        )

    @classmethod
    def from_sql_model(cls, sql_user: SQLUser):
        """Create User instance from SQLAlchemy model"""
        if not sql_user:
            return None
        return cls(
            id=sql_user.id,
            name=sql_user.name,
            age=sql_user.age,
            gender=sql_user.gender,
            height=sql_user.height,
            weight=sql_user.weight,
            bmi=sql_user.bmi,
            region=sql_user.region,
            food_preference=sql_user.food_preference,
            activity_level=sql_user.activity_level,
            meal_timing=sql_user.meal_timing,
            allergies=sql_user.allergies,
            budget=sql_user.budget,
            email=sql_user.email,
            disease=sql_user.disease,
            disease_severity=sql_user.disease_severity,
            medical_conditions=sql_user.medical_conditions,
            sleep_hours=sql_user.sleep_hours,
            goal_type=sql_user.goal_type,
            target_weight_loss=sql_user.target_weight_loss,
            cuisine_preference=sql_user.cuisine_preference,
            profile_complete=sql_user.profile_complete,
            created_at=sql_user.created_at,
            updated_at=sql_user.updated_at,
            # New health fields
            phone_number=sql_user.phone_number,
            disease_duration=sql_user.disease_duration,
            smoking_status=sql_user.smoking_status,
            alcohol_consumption=sql_user.alcohol_consumption,
            state=sql_user.state,
            city=sql_user.city,
            allergy_milk=sql_user.allergy_milk,
            allergy_nuts=sql_user.allergy_nuts,
            allergy_seafood=sql_user.allergy_seafood,
            allergy_egg=sql_user.allergy_egg,
            allergy_gluten=sql_user.allergy_gluten,
            goal_weight_loss=sql_user.goal_weight_loss,
            goal_weight_gain=sql_user.goal_weight_gain,
            goal_maintain_weight=sql_user.goal_maintain_weight,
            goal_muscle_gain=sql_user.goal_muscle_gain,
            goal_reduce_sugar=sql_user.goal_reduce_sugar,
            goal_reduce_cholesterol=sql_user.goal_reduce_cholesterol,
            goal_improve_kidney_health=sql_user.goal_improve_kidney_health,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert User instance to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'gender': self.gender,
            'height': self.height,
            'weight': self.weight,
            'bmi': self.bmi,
            'bmi_category': get_bmi_category(self.bmi) if self.bmi else None,
            'region': self.region,
            'food_preference': self.food_preference,
            'activity_level': self.activity_level,
            'meal_timing': self.meal_timing,
            'allergies': self.allergies,
            'budget': self.budget,
            'email': self.email,
            'disease': self.disease,
            'disease_severity': self.disease_severity,
            'medical_conditions': self.medical_conditions,
            'sleep_hours': self.sleep_hours,
            'goal_type': self.goal_type,
            'target_weight_loss': self.target_weight_loss,
            'cuisine_preference': self.cuisine_preference,
            'profile_complete': bool(self.profile_complete),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.created_at, datetime) else self.created_at,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.updated_at, datetime) else self.updated_at,
            # New health fields
            'phone_number': self.phone_number,
            'disease_duration': self.disease_duration,
            'smoking_status': self.smoking_status,
            'alcohol_consumption': self.alcohol_consumption,
            'state': self.state,
            'city': self.city,
            'allergy_milk': bool(self.allergy_milk),
            'allergy_nuts': bool(self.allergy_nuts),
            'allergy_seafood': bool(self.allergy_seafood),
            'allergy_egg': bool(self.allergy_egg),
            'allergy_gluten': bool(self.allergy_gluten),
            'goal_weight_loss': bool(self.goal_weight_loss),
            'goal_weight_gain': bool(self.goal_weight_gain),
            'goal_maintain_weight': bool(self.goal_maintain_weight),
            'goal_muscle_gain': bool(self.goal_muscle_gain),
            'goal_reduce_sugar': bool(self.goal_reduce_sugar),
            'goal_reduce_cholesterol': bool(self.goal_reduce_cholesterol),
            'goal_improve_kidney_health': bool(self.goal_improve_kidney_health),
        }

    def save(self):
        """Save user to MySQL database using SQLAlchemy session"""
        # Auto-calculate BMI
        if self.bmi is None and self.height and self.weight:
            self.bmi = calculate_bmi(self.height, self.weight)
            
        with get_db_session() as session:
            if self.id:
                # Update User
                sql_user = session.query(SQLUser).filter_by(id=self.id).first()
                if sql_user:
                    sql_user.name = self.name
                    sql_user.age = self.age
                    sql_user.gender = self.gender
                    sql_user.height = self.height
                    sql_user.weight = self.weight
                    sql_user.bmi = self.bmi
                    sql_user.region = self.region
                    sql_user.food_preference = self.food_preference
                    sql_user.activity_level = self.activity_level
                    sql_user.meal_timing = self.meal_timing
                    sql_user.allergies = self.allergies
                    sql_user.budget = self.budget
                    sql_user.email = self.email
                    sql_user.disease = self.disease
                    sql_user.disease_severity = self.disease_severity
                    sql_user.medical_conditions = self.medical_conditions
                    sql_user.sleep_hours = self.sleep_hours
                    sql_user.goal_type = self.goal_type
                    sql_user.target_weight_loss = self.target_weight_loss
                    sql_user.cuisine_preference = self.cuisine_preference
                    sql_user.profile_complete = int(self.profile_complete or 0)
                    # New health fields
                    sql_user.phone_number = self.phone_number
                    sql_user.disease_duration = self.disease_duration
                    sql_user.smoking_status = self.smoking_status
                    sql_user.alcohol_consumption = self.alcohol_consumption
                    sql_user.state = self.state
                    sql_user.city = self.city
                    sql_user.allergy_milk = int(self.allergy_milk or 0)
                    sql_user.allergy_nuts = int(self.allergy_nuts or 0)
                    sql_user.allergy_seafood = int(self.allergy_seafood or 0)
                    sql_user.allergy_egg = int(self.allergy_egg or 0)
                    sql_user.allergy_gluten = int(self.allergy_gluten or 0)
                    sql_user.goal_weight_loss = int(self.goal_weight_loss or 0)
                    sql_user.goal_weight_gain = int(self.goal_weight_gain or 0)
                    sql_user.goal_maintain_weight = int(self.goal_maintain_weight or 0)
                    sql_user.goal_muscle_gain = int(self.goal_muscle_gain or 0)
                    sql_user.goal_reduce_sugar = int(self.goal_reduce_sugar or 0)
                    sql_user.goal_reduce_cholesterol = int(self.goal_reduce_cholesterol or 0)
                    sql_user.goal_improve_kidney_health = int(self.goal_improve_kidney_health or 0)
                    session.commit()
            else:
                # Create User
                sql_user = SQLUser(
                    name=self.name, age=self.age, gender=self.gender, height=self.height,
                    weight=self.weight, bmi=self.bmi, region=self.region, 
                    food_preference=self.food_preference, activity_level=self.activity_level,
                    meal_timing=self.meal_timing, allergies=self.allergies, budget=self.budget,
                    email=self.email, disease=self.disease, disease_severity=self.disease_severity,
                    medical_conditions=self.medical_conditions, sleep_hours=self.sleep_hours,
                    goal_type=self.goal_type, target_weight_loss=self.target_weight_loss,
                    cuisine_preference=self.cuisine_preference, profile_complete=int(self.profile_complete or 0),
                    # New health fields
                    phone_number=self.phone_number,
                    disease_duration=self.disease_duration,
                    smoking_status=self.smoking_status,
                    alcohol_consumption=self.alcohol_consumption,
                    state=self.state,
                    city=self.city,
                    allergy_milk=int(self.allergy_milk or 0),
                    allergy_nuts=int(self.allergy_nuts or 0),
                    allergy_seafood=int(self.allergy_seafood or 0),
                    allergy_egg=int(self.allergy_egg or 0),
                    allergy_gluten=int(self.allergy_gluten or 0),
                    goal_weight_loss=int(self.goal_weight_loss or 0),
                    goal_weight_gain=int(self.goal_weight_gain or 0),
                    goal_maintain_weight=int(self.goal_maintain_weight or 0),
                    goal_muscle_gain=int(self.goal_muscle_gain or 0),
                    goal_reduce_sugar=int(self.goal_reduce_sugar or 0),
                    goal_reduce_cholesterol=int(self.goal_reduce_cholesterol or 0),
                    goal_improve_kidney_health=int(self.goal_improve_kidney_health or 0),
                )
                session.add(sql_user)
                session.commit()
                self.id = sql_user.id
                self.created_at = sql_user.created_at
                self.updated_at = sql_user.updated_at
        return self

    @classmethod
    def get_by_id(cls, user_id: int):
        """Get user by ID"""
        with get_db_session() as session:
            sql_user = session.query(SQLUser).filter_by(id=user_id).first()
            if sql_user:
                return cls.from_sql_model(sql_user)
        return None

    @classmethod
    def get_all(cls):
        """Get all users ordered by created_at desc"""
        with get_db_session() as session:
            rows = session.query(SQLUser).order_by(SQLUser.created_at.desc()).all()
            return [cls.from_sql_model(row) for row in rows]

    @classmethod
    def get_by_email(cls, email: str):
        """Get user by email"""
        with get_db_session() as session:
            sql_user = session.query(SQLUser).filter_by(email=email).first()
            if sql_user:
                return cls.from_sql_model(sql_user)
        return None

    @classmethod
    def delete(cls, user_id: int) -> bool:
        """Delete user by ID"""
        with get_db_session() as session:
            sql_user = session.query(SQLUser).filter_by(id=user_id).first()
            if sql_user:
                session.delete(sql_user)
                session.commit()
                return True
        return False

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', bmi={self.bmi})>"


class UserProfile:
    """Extended user profile with health insights"""
    
    def __init__(self, user: User):
        self.user = user
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get health summary based on user data"""
        summary = {
            'bmi': self.user.bmi,
            'bmi_category': get_bmi_category(self.user.bmi) if self.user.bmi else 'Unknown',
            'age_group': self._get_age_group(),
            'activity_level': self.user.activity_level,
            'dietary_restrictions': self._get_dietary_restrictions()
        }
        return summary
    
    def _get_age_group(self) -> str:
        """Get age group category"""
        if self.user.age < 18:
            return "Child/Adolescent"
        elif 18 <= self.user.age < 30:
            return "Young Adult"
        elif 30 <= self.user.age < 50:
            return "Adult"
        elif 50 <= self.user.age < 65:
            return "Middle-aged"
        else:
            return "Senior"
    
    def _get_dietary_restrictions(self) -> List[str]:
        """Get dietary restrictions based on allergies and preferences"""
        restrictions = []
        if self.user.allergies:
            restrictions.append(f"Allergies: {self.user.allergies}")
        if self.user.food_preference:
            restrictions.append(f"Preference: {self.user.food_preference}")
        return restrictions if restrictions else ["None specified"]


class WeightHistory:
    """Weight tracking history model backed by MySQL/SQLAlchemy"""
    
    def __init__(self, id=None, user_id=None, weight=None, bmi=None, recorded_at=None):
        self.id = id
        self.user_id = user_id
        self.weight = weight
        self.bmi = bmi
        self.recorded_at = recorded_at

    @classmethod
    def from_sql_model(cls, sql_hist: SQLWeightHistory):
        """Create WeightHistory instance from SQLAlchemy model"""
        if not sql_hist:
            return None
        return cls(
            id=sql_hist.id,
            user_id=sql_hist.user_id,
            weight=sql_hist.weight,
            bmi=sql_hist.bmi,
            recorded_at=sql_hist.recorded_at
        )

    def save(self):
        """Save weight entry to MySQL database"""
        with get_db_session() as session:
            sql_hist = SQLWeightHistory(
                user_id=self.user_id,
                weight=self.weight,
                bmi=self.bmi
            )
            session.add(sql_hist)
            session.commit()
            self.id = sql_hist.id
            self.recorded_at = sql_hist.recorded_at
        return self

    @classmethod
    def get_by_user(cls, user_id: int, limit: int = 10):
        """Get weight history for a user"""
        with get_db_session() as session:
            rows = session.query(SQLWeightHistory)\
                          .filter_by(user_id=user_id)\
                          .order_by(SQLWeightHistory.recorded_at.desc())\
                          .limit(limit).all()
            return [cls.from_sql_model(row) for row in rows]

    @classmethod
    def delete(cls, history_id: int) -> bool:
        """Delete weight history entry"""
        with get_db_session() as session:
            sql_hist = session.query(SQLWeightHistory).filter_by(id=history_id).first()
            if sql_hist:
                session.delete(sql_hist)
                session.commit()
                return True
        return False


class HealthGoal:
    """Health goals model backed by MySQL/SQLAlchemy"""
    
    def __init__(self, id=None, user_id=None, goal_type=None, target_value=None,
                 current_value=None, unit=None, deadline=None, status='active',
                 created_at=None, updated_at=None):
        self.id = id
        self.user_id = user_id
        self.goal_type = goal_type
        self.target_value = target_value
        self.current_value = current_value
        self.unit = unit
        self.deadline = deadline
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at

    @classmethod
    def from_sql_model(cls, sql_goal: SQLHealthGoal):
        """Create HealthGoal instance from SQLAlchemy model"""
        if not sql_goal:
            return None
        return cls(
            id=sql_goal.id,
            user_id=sql_goal.user_id,
            goal_type=sql_goal.goal_type,
            target_value=sql_goal.target_value,
            current_value=sql_goal.current_value,
            unit=sql_goal.unit,
            deadline=sql_goal.deadline,
            status=sql_goal.status,
            created_at=sql_goal.created_at,
            updated_at=sql_goal.updated_at
        )

    def save(self):
        """Save health goal to MySQL database"""
        with get_db_session() as session:
            # Parse deadline string to Date object if needed
            deadline_date = self.deadline
            if isinstance(deadline_date, str):
                try:
                    deadline_date = datetime.strptime(deadline_date, '%Y-%m-%d').date()
                except ValueError:
                    deadline_date = None
                    
            if self.id:
                sql_goal = session.query(SQLHealthGoal).filter_by(id=self.id).first()
                if sql_goal:
                    sql_goal.goal_type = self.goal_type
                    sql_goal.target_value = self.target_value
                    sql_goal.current_value = self.current_value
                    sql_goal.unit = self.unit
                    sql_goal.deadline = deadline_date
                    sql_goal.status = self.status
                    session.commit()
            else:
                sql_goal = SQLHealthGoal(
                    user_id=self.user_id,
                    goal_type=self.goal_type,
                    target_value=self.target_value,
                    current_value=self.current_value,
                    unit=self.unit,
                    deadline=deadline_date,
                    status=self.status
                )
                session.add(sql_goal)
                session.commit()
                self.id = sql_goal.id
                self.created_at = sql_goal.created_at
                self.updated_at = sql_goal.updated_at
        return self

    @classmethod
    def get_by_user(cls, user_id: int):
        """Get health goals for a user"""
        with get_db_session() as session:
            rows = session.query(SQLHealthGoal)\
                          .filter_by(user_id=user_id)\
                          .order_by(SQLHealthGoal.created_at.desc()).all()
            return [cls.from_sql_model(row) for row in rows]

    @classmethod
    def get_by_id(cls, goal_id: int):
        """Get health goal by ID"""
        with get_db_session() as session:
            sql_goal = session.query(SQLHealthGoal).filter_by(id=goal_id).first()
            if sql_goal:
                return cls.from_sql_model(sql_goal)
        return None

    @classmethod
    def delete(cls, goal_id: int) -> bool:
        """Delete health goal"""
        with get_db_session() as session:
            sql_goal = session.query(SQLHealthGoal).filter_by(id=goal_id).first()
            if sql_goal:
                session.delete(sql_goal)
                session.commit()
                return True
        return False

    def get_progress_percentage(self) -> float:
        """Calculate progress percentage towards goal"""
        if self.target_value and self.current_value:
            if self.goal_type == 'weight_loss':
                # Progress is how much lost vs target
                return min(100.0, (self.current_value / self.target_value) * 100.0)
            else:
                return min(100.0, (self.current_value / self.target_value) * 100.0)
        return 0.0


class Exercise:
    """Exercise model backed by MySQL/SQLAlchemy exercise_library table"""
    
    def __init__(self, id=None, disease=None, severity=None, exercise_name=None,
                 duration=None, frequency=None, calories_burned_per_session=None,
                 precautions=None, image_url=None, created_at=None):
        self.id = id
        self.disease = disease
        self.severity = severity
        self.exercise_name = exercise_name
        self.duration = duration
        self.frequency = frequency
        self.calories_burned_per_session = calories_burned_per_session
        self.precautions = precautions
        self.image_url = image_url
        self.created_at = created_at

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create Exercise instance from dictionary"""
        return cls(
            id=data.get('id'),
            disease=data.get('disease'),
            severity=data.get('severity'),
            exercise_name=data.get('exercise_name'),
            duration=data.get('duration'),
            frequency=data.get('frequency'),
            calories_burned_per_session=data.get('calories_burned_per_session'),
            precautions=data.get('precautions'),
            image_url=data.get('image_url'),
            created_at=data.get('created_at')
        )

    @classmethod
    def from_sql_model(cls, sql_ex: SQLExercise):
        """Create Exercise instance from SQLAlchemy model"""
        if not sql_ex:
            return None
        return cls(
            id=sql_ex.id,
            disease=sql_ex.disease.disease_name if sql_ex.disease else 'normal',
            severity=sql_ex.severity,
            exercise_name=sql_ex.exercise_name,
            duration=sql_ex.duration,
            frequency=sql_ex.frequency,
            calories_burned_per_session=sql_ex.calories_burned_per_session,
            precautions=sql_ex.precautions,
            image_url=sql_ex.image_url,
            created_at=sql_ex.created_at
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert Exercise instance to dictionary"""
        return {
            'id': self.id,
            'disease': self.disease,
            'severity': self.severity,
            'exercise_name': self.exercise_name,
            'duration': self.duration,
            'frequency': self.frequency,
            'calories_burned_per_session': self.calories_burned_per_session,
            'precautions': self.precautions,
            'image_url': self.image_url,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.created_at, datetime) else self.created_at
        }

    def save(self):
        """Save exercise to MySQL exercise_library table"""
        with get_db_session() as session:
            # Find the corresponding disease record
            disease_rec = session.query(SQLDisease).filter_by(disease_name=self.disease.lower()).first()
            if not disease_rec:
                disease_rec = SQLDisease(disease_name=self.disease.lower(), description=f"{self.disease.capitalize()} profile")
                session.add(disease_rec)
                session.flush()

            if self.id:
                sql_ex = session.query(SQLExercise).filter_by(id=self.id).first()
                if sql_ex:
                    sql_ex.disease_id = disease_rec.id
                    sql_ex.severity = self.severity
                    sql_ex.exercise_name = self.exercise_name
                    sql_ex.duration = self.duration
                    sql_ex.frequency = self.frequency
                    sql_ex.calories_burned_per_session = self.calories_burned_per_session
                    sql_ex.precautions = self.precautions
                    sql_ex.image_url = self.image_url
                    session.commit()
            else:
                sql_ex = SQLExercise(
                    disease_id=disease_rec.id,
                    severity=self.severity,
                    exercise_name=self.exercise_name,
                    duration=self.duration,
                    frequency=self.frequency,
                    calories_burned_per_session=self.calories_burned_per_session,
                    precautions=self.precautions,
                    image_url=self.image_url
                )
                session.add(sql_ex)
                session.commit()
                self.id = sql_ex.id
                self.created_at = sql_ex.created_at
        return self

    @classmethod
    def get_by_id(cls, exercise_id: int):
        """Get exercise by ID"""
        with get_db_session() as session:
            sql_ex = session.query(SQLExercise).filter_by(id=exercise_id).first()
            if sql_ex:
                return cls.from_sql_model(sql_ex)
        return None

    @classmethod
    def get_by_disease_severity(cls, disease: str, severity: str):
        """Get exercises by disease and severity"""
        with get_db_session() as session:
            # Find disease record
            disease_rec = session.query(SQLDisease).filter_by(disease_name=disease.lower()).first()
            if not disease_rec:
                return []
            rows = session.query(SQLExercise)\
                          .filter_by(disease_id=disease_rec.id, severity=severity.lower())\
                          .order_by(SQLExercise.id).all()
            return [cls.from_sql_model(row) for row in rows]

    @classmethod
    def get_all(cls):
        """Get all exercises ordered by disease and severity"""
        with get_db_session() as session:
            rows = session.query(SQLExercise).join(SQLDisease).order_by(SQLDisease.disease_name, SQLExercise.severity, SQLExercise.id).all()
            return [cls.from_sql_model(row) for row in rows]

    @classmethod
    def delete(cls, exercise_id: int) -> bool:
        """Delete exercise by ID"""
        with get_db_session() as session:
            sql_ex = session.query(SQLExercise).filter_by(id=exercise_id).first()
            if sql_ex:
                session.delete(sql_ex)
                session.commit()
                return True
        return False

    def __repr__(self):
        return f"<Exercise(id={self.id}, name='{self.exercise_name}', disease='{self.disease}', severity='{self.severity}')>"
