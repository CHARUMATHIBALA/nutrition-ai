-- MySQL Schema for Personalized Nutrition and Exercise Recommendation System
-- Database name: nutrition_db

CREATE DATABASE IF NOT EXISTS nutrition_db;
USE nutrition_db;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    age INT NOT NULL,
    gender VARCHAR(10) NOT NULL,
    height DOUBLE NOT NULL,
    weight DOUBLE NOT NULL,
    bmi DOUBLE NOT NULL,
    region VARCHAR(100),
    food_preference VARCHAR(100),
    activity_level VARCHAR(100),
    meal_timing VARCHAR(100),
    allergies VARCHAR(255),
    budget VARCHAR(100),
    email VARCHAR(255) NOT NULL,
    disease VARCHAR(100),
    disease_severity VARCHAR(100),
    medical_conditions TEXT,
    sleep_hours VARCHAR(50),
    goal_type VARCHAR(100),
    target_weight_loss DOUBLE,
    cuisine_preference VARCHAR(100),
    profile_complete INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_email (email),
    CONSTRAINT chk_gender CHECK (gender IN ('Male', 'Female', 'Other')),
    CONSTRAINT chk_age CHECK (age >= 0),
    CONSTRAINT chk_bmi CHECK (bmi > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Diseases Lookup Table
CREATE TABLE IF NOT EXISTS diseases (
    id INT AUTO_INCREMENT PRIMARY KEY,
    disease_name VARCHAR(100) NOT NULL,
    description TEXT,
    UNIQUE KEY uq_disease_name (disease_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Food Items Table
CREATE TABLE IF NOT EXISTS food_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dish_name VARCHAR(255) NOT NULL,
    energy_density DOUBLE,
    protein_carb_ratio DOUBLE,
    fiber_carb_ratio DOUBLE,
    nutrient_density_score DOUBLE,
    vegan TINYINT DEFAULT 0,
    vegetarian TINYINT DEFAULT 0,
    gluten_free TINYINT DEFAULT 0,
    diabetic_friendly TINYINT DEFAULT 0,
    hypertension_friendly TINYINT DEFAULT 0,
    kidney_friendly TINYINT DEFAULT 0,
    obesity_friendly TINYINT DEFAULT 0,
    heart_disease_friendly TINYINT DEFAULT 0,
    UNIQUE KEY uq_dish_name (dish_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Nutrition Facts Table (1-to-1 relationship with food_items)
CREATE TABLE IF NOT EXISTS nutrition_facts (
    food_id INT PRIMARY KEY,
    calories DOUBLE NOT NULL,
    carbohydrates DOUBLE NOT NULL,
    protein DOUBLE NOT NULL,
    fats DOUBLE NOT NULL,
    free_sugar DOUBLE NOT NULL,
    fibre DOUBLE NOT NULL,
    sodium DOUBLE NOT NULL,
    calcium DOUBLE NOT NULL,
    iron DOUBLE NOT NULL,
    vitamin_c DOUBLE NOT NULL,
    folate DOUBLE NOT NULL,
    FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE CASCADE,
    CONSTRAINT chk_calories CHECK (calories >= 0),
    CONSTRAINT chk_macros CHECK (carbohydrates >= 0 AND protein >= 0 AND fats >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Exercise Library Table
CREATE TABLE IF NOT EXISTS exercise_library (
    id INT AUTO_INCREMENT PRIMARY KEY,
    disease_id INT,
    severity VARCHAR(50) NOT NULL,
    exercise_name VARCHAR(255) NOT NULL,
    duration VARCHAR(50) NOT NULL,
    frequency VARCHAR(50) NOT NULL,
    calories_burned_per_session DOUBLE,
    precautions TEXT,
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE SET NULL,
    CONSTRAINT chk_exercise_severity CHECK (severity IN ('mild', 'moderate', 'severe', 'normal'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Recommendations Logs Table
CREATE TABLE IF NOT EXISTS recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    food_id INT NOT NULL,
    recommendation_score DOUBLE,
    health_score DOUBLE,
    nutrition_score DOUBLE,
    content_score DOUBLE,
    collab_score DOUBLE,
    hybrid_score DOUBLE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Recommendation History Table
CREATE TABLE IF NOT EXISTS recommendation_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    disease VARCHAR(100),
    severity VARCHAR(50),
    recommended_foods TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Favorites Table
CREATE TABLE IF NOT EXISTS favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    food_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE CASCADE,
    UNIQUE KEY uq_user_favorite (user_id, food_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. User Preferences Table
CREATE TABLE IF NOT EXISTS user_preferences (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    preference_key VARCHAR(100) NOT NULL,
    preference_value VARCHAR(255) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Activity Logs Table (completion tracker)
CREATE TABLE IF NOT EXISTS activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    activity_type VARCHAR(100) NOT NULL,
    day_number INT NOT NULL,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT chk_activity_type CHECK (activity_type IN ('meal_breakfast', 'meal_lunch', 'meal_dinner', 'meal_snack', 'exercise')),
    CONSTRAINT chk_day_number CHECK (day_number >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. Model Predictions Table (severity history logs)
CREATE TABLE IF NOT EXISTS model_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    disease_id INT,
    predicted_severity VARCHAR(50) NOT NULL,
    confidence_score DOUBLE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE SET NULL,
    CONSTRAINT chk_pred_severity CHECK (predicted_severity IN ('mild', 'moderate', 'severe', 'normal'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. System Logs Table
CREATE TABLE IF NOT EXISTS system_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    log_level VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    module_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. Weight Tracking History Table (for user analytics and charting)
CREATE TABLE IF NOT EXISTS weight_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    weight DOUBLE NOT NULL,
    bmi DOUBLE NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. Health Goals Table (for tracking user goals)
CREATE TABLE IF NOT EXISTS health_goals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    goal_type VARCHAR(100) NOT NULL,
    target_value DOUBLE,
    current_value DOUBLE,
    unit VARCHAR(50),
    deadline DATE,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 15. Meal Plans Table (for storing generated 7-day meal plans)
CREATE TABLE IF NOT EXISTS meal_plans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    disease VARCHAR(100),
    severity VARCHAR(50),
    goal VARCHAR(100),
    daily_calories INT,
    diet_type VARCHAR(100),
    plan_data JSON NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT chk_meal_severity CHECK (severity IN ('mild', 'moderate', 'severe', 'normal'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 16. Exercise Plans Table (for storing generated weekly exercise plans)
CREATE TABLE IF NOT EXISTS exercise_plans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    disease VARCHAR(100),
    severity VARCHAR(50),
    plan_data JSON NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT chk_exercise_plan_severity CHECK (severity IN ('mild', 'moderate', 'severe', 'normal'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Indexes for performance
CREATE INDEX idx_meal_plans_user_id ON meal_plans(user_id);
CREATE INDEX idx_exercise_plans_user_id ON exercise_plans(user_id);
CREATE INDEX idx_meal_plans_generated_at ON meal_plans(generated_at);
CREATE INDEX idx_exercise_plans_generated_at ON exercise_plans(generated_at);
CREATE INDEX idx_weight_history_user_id ON weight_history(user_id);
CREATE INDEX idx_weight_history_recorded_at ON weight_history(recorded_at);
CREATE INDEX idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_completed_at ON activity_logs(completed_at);

-- Database View: Food nutrition fact summary profile
CREATE OR REPLACE VIEW view_food_nutrition_profile AS
SELECT 
    f.id AS food_id,
    f.dish_name,
    n.calories,
    n.carbohydrates,
    n.protein,
    n.fats,
    n.free_sugar,
    n.fibre,
    n.sodium,
    f.nutrient_density_score,
    f.vegan,
    f.vegetarian,
    f.gluten_free,
    f.diabetic_friendly,
    f.kidney_friendly,
    f.obesity_friendly,
    f.heart_disease_friendly
FROM food_items f
JOIN nutrition_facts n ON f.id = n.food_id;
