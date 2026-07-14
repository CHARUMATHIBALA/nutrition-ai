"""
Database setup. Initializes SQLite tables.

Author: Antigravity AI
Date: July 2026
"""

import os
import sys
import sqlite3
import logging
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# SQLite DB path
DB_PATH = os.path.join(os.path.dirname(__file__), 'users.db')


def get_db_path():
    """Get the SQLite database file path"""
    return DB_PATH


@contextmanager
def get_db_connection():
    """Context manager for SQLite database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Initialize SQLite tables"""
    logger.info("Initializing database schemas...")
        
    # SQLite table initialization
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    gender TEXT NOT NULL,
                    height REAL NOT NULL,
                    weight REAL NOT NULL,
                    bmi REAL NOT NULL,
                    region TEXT,
                    food_preference TEXT,
                    activity_level TEXT,
                    meal_timing TEXT,
                    allergies TEXT,
                    budget TEXT,
                    email TEXT UNIQUE,
                    disease TEXT,
                    disease_severity TEXT,
                    medical_conditions TEXT,
                    sleep_hours TEXT,
                    goal_type TEXT,
                    target_weight_loss REAL,
                    cuisine_preference TEXT,
                    profile_complete INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    phone_number TEXT,
                    disease_duration TEXT,
                    smoking_status TEXT DEFAULT 'Non-smoker',
                    alcohol_consumption TEXT DEFAULT 'None',
                    state TEXT,
                    city TEXT,
                    allergy_milk INTEGER DEFAULT 0,
                    allergy_nuts INTEGER DEFAULT 0,
                    allergy_seafood INTEGER DEFAULT 0,
                    allergy_egg INTEGER DEFAULT 0,
                    allergy_gluten INTEGER DEFAULT 0,
                    goal_weight_loss INTEGER DEFAULT 0,
                    goal_weight_gain INTEGER DEFAULT 0,
                    goal_maintain_weight INTEGER DEFAULT 0,
                    goal_muscle_gain INTEGER DEFAULT 0,
                    goal_reduce_sugar INTEGER DEFAULT 0,
                    goal_reduce_cholesterol INTEGER DEFAULT 0,
                    goal_improve_kidney_health INTEGER DEFAULT 0
                )
            ''')
            # Add new columns if they don't exist (for existing databases)
            new_columns = [
                ('phone_number', 'TEXT'),
                ('disease_duration', 'TEXT'),
                ('smoking_status', 'TEXT DEFAULT \'Non-smoker\''),
                ('alcohol_consumption', 'TEXT DEFAULT \'None\''),
                ('state', 'TEXT'),
                ('city', 'TEXT'),
                ('allergy_milk', 'INTEGER DEFAULT 0'),
                ('allergy_nuts', 'INTEGER DEFAULT 0'),
                ('allergy_seafood', 'INTEGER DEFAULT 0'),
                ('allergy_egg', 'INTEGER DEFAULT 0'),
                ('allergy_gluten', 'INTEGER DEFAULT 0'),
                ('goal_weight_loss', 'INTEGER DEFAULT 0'),
                ('goal_weight_gain', 'INTEGER DEFAULT 0'),
                ('goal_maintain_weight', 'INTEGER DEFAULT 0'),
                ('goal_muscle_gain', 'INTEGER DEFAULT 0'),
                ('goal_reduce_sugar', 'INTEGER DEFAULT 0'),
                ('goal_reduce_cholesterol', 'INTEGER DEFAULT 0'),
                ('goal_improve_kidney_health', 'INTEGER DEFAULT 0'),
            ]
            cursor.execute("PRAGMA table_info(users)")
            existing_columns = [row[1] for row in cursor.fetchall()]
            for col_name, col_def in new_columns:
                if col_name not in existing_columns:
                    try:
                        cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")
                        logger.info(f"Added column {col_name} to users table")
                    except Exception as e:
                        logger.warning(f"Could not add column {col_name}: {e}")
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS weight_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    weight REAL NOT NULL,
                    bmi REAL NOT NULL,
                    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS health_goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    goal_type TEXT NOT NULL,
                    target_value REAL,
                    current_value REAL,
                    unit TEXT,
                    deadline DATE,
                    status TEXT DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recommendation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    disease TEXT,
                    severity TEXT,
                    recommended_foods TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exercises (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    disease TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    exercise_name TEXT NOT NULL,
                    duration TEXT NOT NULL,
                    frequency TEXT NOT NULL,
                    calories_burned_per_session REAL,
                    precautions TEXT,
                    image_url TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sqlite_weight_user ON weight_history(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sqlite_goals_user ON health_goals(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sqlite_rec_user ON recommendation_history(user_id)')
            conn.commit()
    except Exception as sqle:
        logger.error(f"Local SQLite fallback setup failed: {sqle}")


def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    """Calculate BMI from height (cm) and weight (kg)"""
    if not height_cm or not weight_kg:
        return 0.0
    height_m = height_cm / 100.0
    return round(weight_kg / (height_m ** 2), 2)


def get_bmi_category(bmi: float) -> str:
    """Get BMI category based on BMI value"""
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 25:
        return "Normal"
    elif 25 <= bmi < 30:
        return "Overweight"
    else:
        return "Obese"
