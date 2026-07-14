"""
Database configuration and SQLAlchemy ORM Models.

This module provides the connection engine, session management, and SQLAlchemy models 
for all normalized relational tables. Supports connection pooling, automatic reconnect,
and environment variable configuration.

Author: Antigravity AI
Date: July 2026
"""

import os
import logging
from datetime import datetime
from contextlib import contextmanager
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, ForeignKey, 
    DateTime, Date, Boolean, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, scoped_session

# Setup logging
logger = logging.getLogger(__name__)

# Connection parameters parsed from environment variables with safe defaults
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '3306')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')  # default to empty password
DB_NAME = os.getenv('DB_NAME', 'nutrition_db')

# Declare Base first!
Base = declarative_base()


# -------------------------------------------------------------
# SQLAlchemy Models Mapping Relational Database Tables
# -------------------------------------------------------------

class User(Base):
    """User profile data table"""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)
    height = Column(Float, nullable=False)
    weight = Column(Float, nullable=False)
    bmi = Column(Float, nullable=False)
    region = Column(String(100))
    food_preference = Column(String(100))
    activity_level = Column(String(100))
    meal_timing = Column(String(100))
    allergies = Column(String(255))
    budget = Column(String(100))
    email = Column(String(255), nullable=False, unique=True)
    disease = Column(String(100))
    disease_severity = Column(String(100))
    medical_conditions = Column(Text)
    sleep_hours = Column(String(50))
    goal_type = Column(String(100))
    target_weight_loss = Column(Float)
    cuisine_preference = Column(String(100))
    profile_complete = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # New health information fields
    phone_number = Column(String(20))
    disease_duration = Column(String(50))
    smoking_status = Column(String(50), default='Non-smoker')
    alcohol_consumption = Column(String(50), default='None')
    state = Column(String(100))
    city = Column(String(100))
    allergy_milk = Column(Boolean, default=0)
    allergy_nuts = Column(Boolean, default=0)
    allergy_seafood = Column(Boolean, default=0)
    allergy_egg = Column(Boolean, default=0)
    allergy_gluten = Column(Boolean, default=0)
    goal_weight_loss = Column(Boolean, default=0)
    goal_weight_gain = Column(Boolean, default=0)
    goal_maintain_weight = Column(Boolean, default=0)
    goal_muscle_gain = Column(Boolean, default=0)
    goal_reduce_sugar = Column(Boolean, default=0)
    goal_reduce_cholesterol = Column(Boolean, default=0)
    goal_improve_kidney_health = Column(Boolean, default=0)

    # Relationships
    weight_history = relationship("WeightHistory", back_populates="user", cascade="all, delete-orphan")
    health_goals = relationship("HealthGoal", back_populates="user", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")
    rec_history = relationship("RecommendationHistory", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="user", cascade="all, delete-orphan")
    predictions = relationship("ModelPrediction", back_populates="user", cascade="all, delete-orphan")
    meal_plans = relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")
    exercise_plans = relationship("ExercisePlan", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("gender IN ('Male', 'Female', 'Other')", name="chk_gender"),
        CheckConstraint("age >= 0", name="chk_age"),
        CheckConstraint("bmi > 0", name="chk_bmi"),
    )

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'age': self.age, 'gender': self.gender,
            'height': self.height, 'weight': self.weight, 'bmi': self.bmi,
            'region': self.region, 'food_preference': self.food_preference,
            'activity_level': self.activity_level, 'meal_timing': self.meal_timing,
            'allergies': self.allergies, 'budget': self.budget, 'email': self.email,
            'disease': self.disease, 'disease_severity': self.disease_severity,
            'medical_conditions': self.medical_conditions, 'sleep_hours': self.sleep_hours,
            'goal_type': self.goal_type, 'target_weight_loss': self.target_weight_loss,
            'cuisine_preference': self.cuisine_preference, 'profile_complete': bool(self.profile_complete),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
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


class Disease(Base):
    """Diseases list table"""
    __tablename__ = 'diseases'

    id = Column(Integer, primary_key=True, autoincrement=True)
    disease_name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)

    # Relationships
    exercises = relationship("ExerciseLibrary", back_populates="disease", cascade="all, delete-orphan")
    predictions = relationship("ModelPrediction", back_populates="disease")


class FoodItem(Base):
    """Food items catalog table"""
    __tablename__ = 'food_items'

    id = Column(Integer, primary_key=True, autoincrement=True)
    dish_name = Column(String(255), nullable=False, unique=True)
    energy_density = Column(Float)
    protein_carb_ratio = Column(Float)
    fiber_carb_ratio = Column(Float)
    nutrient_density_score = Column(Float)
    vegan = Column(Integer, default=0)
    vegetarian = Column(Integer, default=0)
    gluten_free = Column(Integer, default=0)
    diabetic_friendly = Column(Integer, default=0)
    hypertension_friendly = Column(Integer, default=0)
    kidney_friendly = Column(Integer, default=0)
    obesity_friendly = Column(Integer, default=0)
    heart_disease_friendly = Column(Integer, default=0)

    # Relationships
    nutrition_facts = relationship("NutritionFact", back_populates="food_item", uselist=False, cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="food_item", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="food_item", cascade="all, delete-orphan")


class NutritionFact(Base):
    """Nutritional statistics linked 1-to-1 to food items"""
    __tablename__ = 'nutrition_facts'

    food_id = Column(Integer, ForeignKey('food_items.id', ondelete='CASCADE'), primary_key=True)
    calories = Column(Float, nullable=False)
    carbohydrates = Column(Float, nullable=False)
    protein = Column(Float, nullable=False)
    fats = Column(Float, nullable=False)
    free_sugar = Column(Float, nullable=False)
    fibre = Column(Float, nullable=False)
    sodium = Column(Float, nullable=False)
    calcium = Column(Float, nullable=False)
    iron = Column(Float, nullable=False)
    vitamin_c = Column(Float, nullable=False)
    folate = Column(Float, nullable=False)

    # Relationships
    food_item = relationship("FoodItem", back_populates="nutrition_facts")

    __table_args__ = (
        CheckConstraint("calories >= 0", name="chk_calories"),
        CheckConstraint("carbohydrates >= 0 AND protein >= 0 AND fats >= 0", name="chk_macros"),
    )


class ExerciseLibrary(Base):
    """Exercises template records"""
    __tablename__ = 'exercise_library'

    id = Column(Integer, primary_key=True, autoincrement=True)
    disease_id = Column(Integer, ForeignKey('diseases.id', ondelete='SET NULL'))
    severity = Column(String(50), nullable=False)
    exercise_name = Column(String(255), nullable=False)
    duration = Column(String(50), nullable=False)
    frequency = Column(String(50), nullable=False)
    calories_burned_per_session = Column(Float)
    precautions = Column(Text)
    image_url = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    disease = relationship("Disease", back_populates="exercises")

    __table_args__ = (
        CheckConstraint("severity IN ('mild', 'moderate', 'severe', 'normal')", name="chk_exercise_severity"),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'disease': self.disease.disease_name if self.disease else 'none',
            'severity': self.severity,
            'exercise_name': self.exercise_name,
            'duration': self.duration,
            'frequency': self.frequency,
            'calories_burned_per_session': self.calories_burned_per_session,
            'precautions': self.precautions,
            'image_url': self.image_url,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class Recommendation(Base):
    """Individual recommendations logs"""
    __tablename__ = 'recommendations'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    food_id = Column(Integer, ForeignKey('food_items.id', ondelete='CASCADE'), nullable=False)
    recommendation_score = Column(Float)
    health_score = Column(Float)
    nutrition_score = Column(Float)
    content_score = Column(Float)
    collab_score = Column(Float)
    hybrid_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="recommendations")
    food_item = relationship("FoodItem", back_populates="recommendations")


class RecommendationHistory(Base):
    """Historical batches of recommendations recommended to users"""
    __tablename__ = 'recommendation_history'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    disease = Column(String(100))
    severity = Column(String(50))
    recommended_foods = Column(Text, nullable=False)  # JSON-encoded array of food names
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="rec_history")


class Favorite(Base):
    """User favorites tables"""
    __tablename__ = 'favorites'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    food_id = Column(Integer, ForeignKey('food_items.id', ondelete='CASCADE'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="favorites")
    food_item = relationship("FoodItem", back_populates="favorites")

    __table_args__ = (
        UniqueConstraint('user_id', 'food_id', name='uq_user_favorite'),
    )


class UserPreference(Base):
    """User preference parameters table"""
    __tablename__ = 'user_preferences'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    preference_key = Column(String(100), nullable=False)
    preference_value = Column(String(255), nullable=False)

    # Relationships
    user = relationship("User", back_populates="preferences")


class ActivityLog(Base):
    """Patient completion logs"""
    __tablename__ = 'activity_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    activity_type = Column(String(100), nullable=False)
    day_number = Column(Integer, nullable=False)
    completed_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="activity_logs")

    __table_args__ = (
        CheckConstraint("activity_type IN ('meal_breakfast', 'meal_lunch', 'meal_dinner', 'meal_snack', 'exercise')", name="chk_activity_type"),
        CheckConstraint("day_number >= 0", name="chk_day_number"),
    )


class ModelPrediction(Base):
    """Predictive logs for ML models"""
    __tablename__ = 'model_predictions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    disease_id = Column(Integer, ForeignKey('diseases.id', ondelete='SET NULL'))
    predicted_severity = Column(String(50), nullable=False)
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="predictions")
    disease = relationship("Disease", back_populates="predictions")

    __table_args__ = (
        CheckConstraint("predicted_severity IN ('mild', 'moderate', 'severe', 'normal')", name="chk_pred_severity"),
    )


class SystemLog(Base):
    """System operations logs"""
    __tablename__ = 'system_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    log_level = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    module_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)


class WeightHistory(Base):
    """User weight history tracker"""
    __tablename__ = 'weight_history'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    weight = Column(Float, nullable=False)
    bmi = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="weight_history")


class HealthGoal(Base):
    """Health goals tracker"""
    __tablename__ = 'health_goals'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    goal_type = Column(String(100), nullable=False)
    target_value = Column(Float)
    current_value = Column(Float)
    unit = Column(String(50))
    deadline = Column(Date)
    status = Column(String(50), default='active')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="health_goals")


class MealPlan(Base):
    """Generated 7-day meal plans"""
    __tablename__ = 'meal_plans'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    disease = Column(String(100))
    severity = Column(String(50))
    goal = Column(String(100))
    daily_calories = Column(Integer)
    diet_type = Column(String(100))
    plan_data = Column(Text, nullable=False)  # JSON-encoded meal plan
    generated_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="meal_plans")

    __table_args__ = (
        CheckConstraint("severity IN ('mild', 'moderate', 'severe', 'normal')", name="chk_meal_severity"),
    )


class ExercisePlan(Base):
    """Generated weekly exercise plans"""
    __tablename__ = 'exercise_plans'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    disease = Column(String(100))
    severity = Column(String(50))
    plan_data = Column(Text, nullable=False)  # JSON-encoded exercise plan
    generated_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="exercise_plans")

    __table_args__ = (
        CheckConstraint("severity IN ('mild', 'moderate', 'severe', 'normal')", name="chk_exercise_plan_severity"),
    )


# Now set up the engine and sessions!
# Build SQLAlchemy connection URL (mysql+pymysql)
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

try:
    # Initialize Engine with Connection Pooling and Automatic Reconnect capabilities
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,
        max_overflow=20,
        pool_recycle=3600,
        pool_pre_ping=True,  # Enables "ping" check on checkout to reconnect if database timed out
        echo=False
    )
    # Eagerly check connection status to trigger fallback if MySQL is stopped
    from sqlalchemy import text
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        
    # Thread-safe session registry
    SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))
    # Create all tables now that models are defined
    Base.metadata.create_all(bind=engine)
except Exception as e:
    logger.warning(f"MySQL connection to {DATABASE_URL} failed: {e}. Falling back to SQLite.")
    # Fallback SQLite configuration for local safety and resilience testing if MySQL is unavailable
    FALLBACK_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'users.db')
    DATABASE_URL = f"sqlite:///{FALLBACK_DB}"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))
    # Create all tables for SQLite fallback too
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_db_session():
    """Provide a transactional scope around a series of operations."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database transaction error, state rolled back: {e}")
        raise e
    finally:
        session.close()


def init_mysql_tables():
    """Initializes schema tables in MySQL"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("SQLAlchemy metadata schema creation successfully processed.")
    except Exception as e:
        logger.error(f"Error occurred during SQLAlchemy table schema initialization: {e}")
        raise e
