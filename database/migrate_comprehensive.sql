-- Comprehensive Migration Script
-- This script applies all database schema updates in order
-- Run this to update the database to the latest schema version

USE nutrition_db;

-- ============================================
-- PART 1: Add Health Information Fields to Users Table
-- ============================================

-- Add new columns to users table (if they don't exist)
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS phone_number VARCHAR(20),
ADD COLUMN IF NOT EXISTS disease_duration VARCHAR(50),
ADD COLUMN IF NOT EXISTS smoking_status VARCHAR(50) DEFAULT 'Non-smoker',
ADD COLUMN IF NOT EXISTS alcohol_consumption VARCHAR(50) DEFAULT 'None',
ADD COLUMN IF NOT EXISTS state VARCHAR(100),
ADD COLUMN IF NOT EXISTS city VARCHAR(100),
ADD COLUMN IF NOT EXISTS allergy_milk BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS allergy_nuts BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS allergy_seafood BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS allergy_egg BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS allergy_gluten BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_weight_loss BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_weight_gain BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_maintain_weight BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_muscle_gain BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_reduce_sugar BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_reduce_cholesterol BOOLEAN DEFAULT 0,
ADD COLUMN IF NOT EXISTS goal_improve_kidney_health BOOLEAN DEFAULT 0;

-- Add constraints for smoking status (if they don't exist)
ALTER TABLE users 
ADD CONSTRAINT IF NOT EXISTS chk_smoking_status CHECK (smoking_status IN ('Non-smoker', 'Former smoker', 'Current smoker'));

-- Add constraints for alcohol consumption (if they don't exist)
ALTER TABLE users 
ADD CONSTRAINT IF NOT EXISTS chk_alcohol_consumption CHECK (alcohol_consumption IN ('None', 'Occasional', 'Moderate', 'Heavy'));

-- ============================================
-- PART 2: Add Meal Plans Table
-- ============================================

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

-- ============================================
-- PART 3: Add Exercise Plans Table
-- ============================================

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

-- ============================================
-- PART 4: Add Performance Indexes
-- ============================================

-- Indexes for meal_plans
CREATE INDEX IF NOT EXISTS idx_meal_plans_user_id ON meal_plans(user_id);
CREATE INDEX IF NOT EXISTS idx_meal_plans_generated_at ON meal_plans(generated_at);

-- Indexes for exercise_plans
CREATE INDEX IF NOT EXISTS idx_exercise_plans_user_id ON exercise_plans(user_id);
CREATE INDEX IF NOT EXISTS idx_exercise_plans_generated_at ON exercise_plans(generated_at);

-- Indexes for weight_history
CREATE INDEX IF NOT EXISTS idx_weight_history_user_id ON weight_history(user_id);
CREATE INDEX IF NOT EXISTS idx_weight_history_recorded_at ON weight_history(recorded_at);

-- Indexes for activity_logs
CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_completed_at ON activity_logs(completed_at);

-- Indexes for recommendations
CREATE INDEX IF NOT EXISTS idx_recommendations_user_id ON recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_food_id ON recommendations(food_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_created_at ON recommendations(created_at);

-- Indexes for favorites
CREATE INDEX IF NOT EXISTS idx_favorites_user_id ON favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_food_id ON favorites(food_id);

-- ============================================
-- PART 5: Verify Data Integrity
-- ============================================

-- Check for duplicate users (should return 0 rows)
SELECT email, COUNT(*) as count 
FROM users 
GROUP BY email 
HAVING COUNT(*) > 1;

-- Verify foreign key relationships
SELECT 
    TABLE_NAME, 
    COLUMN_NAME, 
    REFERENCED_TABLE_NAME, 
    REFERENCED_COLUMN_NAME
FROM 
    INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE 
    TABLE_SCHEMA = 'nutrition_db'
    AND REFERENCED_TABLE_NAME IS NOT NULL;

-- ============================================
-- PART 6: Summary
-- ============================================

SELECT 'Migration completed successfully!' as status;
SELECT COUNT(*) as table_count FROM information_schema.tables WHERE table_schema = 'nutrition_db';
SELECT COUNT(*) as index_count FROM information_schema.statistics WHERE table_schema = 'nutrition_db';
