-- Migration script to add MealPlan and ExercisePlan tables
-- Run this to update the database schema

USE nutrition_db;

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

-- Add index for faster lookups
CREATE INDEX idx_meal_plans_user_id ON meal_plans(user_id);
CREATE INDEX idx_exercise_plans_user_id ON exercise_plans(user_id);
CREATE INDEX idx_meal_plans_generated_at ON meal_plans(generated_at);
CREATE INDEX idx_exercise_plans_generated_at ON exercise_plans(generated_at);
