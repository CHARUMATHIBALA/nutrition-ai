-- Indexing Optimization SQL Script for high performance query resolution
USE nutrition_db;

-- Users Indexes
CREATE UNIQUE INDEX IF NOT EXISTS idx_user_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_user_disease_severity ON users(disease, disease_severity);

-- Diseases Indexes
CREATE UNIQUE INDEX IF NOT EXISTS idx_disease_name ON diseases(disease_name);

-- Food Items Indexes
CREATE UNIQUE INDEX IF NOT EXISTS idx_food_dish_name ON food_items(dish_name);
CREATE INDEX IF NOT EXISTS idx_food_diabetic ON food_items(diabetic_friendly);
CREATE INDEX IF NOT EXISTS idx_food_kidney ON food_items(kidney_friendly);
CREATE INDEX IF NOT EXISTS idx_food_obesity ON food_items(obesity_friendly);
CREATE INDEX IF NOT EXISTS idx_food_hypertension ON food_items(hypertension_friendly);
CREATE INDEX IF NOT EXISTS idx_food_heart_disease ON food_items(heart_disease_friendly);

-- Exercise Library Indexes
-- Supports rapid disease-specific precaution and workout lookups
CREATE INDEX IF NOT EXISTS idx_exercise_disease_severity ON exercise_library(disease_id, severity);

-- Recommendations Indexes
CREATE INDEX IF NOT EXISTS idx_rec_user ON recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_rec_history_user ON recommendation_history(user_id);

-- Favorites Indexes
CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_user_fav ON favorites(user_id, food_id);

-- Logs Indexes
CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_prediction_user_disease ON model_predictions(user_id, disease_id);
CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(log_level);

-- Charting and Analytics Indexes
CREATE INDEX IF NOT EXISTS idx_weight_history_user ON weight_history(user_id);
CREATE INDEX IF NOT EXISTS idx_health_goals_user ON health_goals(user_id);
