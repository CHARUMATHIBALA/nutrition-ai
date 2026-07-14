-- Migration script to add new health information fields to users table
-- Run this to update the database schema

USE nutrition_db;

-- Add new columns to users table
ALTER TABLE users 
ADD COLUMN phone_number VARCHAR(20),
ADD COLUMN disease_duration VARCHAR(50),
ADD COLUMN smoking_status VARCHAR(50) DEFAULT 'Non-smoker',
ADD COLUMN alcohol_consumption VARCHAR(50) DEFAULT 'None',
ADD COLUMN state VARCHAR(100),
ADD COLUMN city VARCHAR(100),
ADD COLUMN allergy_milk BOOLEAN DEFAULT 0,
ADD COLUMN allergy_nuts BOOLEAN DEFAULT 0,
ADD COLUMN allergy_seafood BOOLEAN DEFAULT 0,
ADD COLUMN allergy_egg BOOLEAN DEFAULT 0,
ADD COLUMN allergy_gluten BOOLEAN DEFAULT 0,
ADD COLUMN goal_weight_loss BOOLEAN DEFAULT 0,
ADD COLUMN goal_weight_gain BOOLEAN DEFAULT 0,
ADD COLUMN goal_maintain_weight BOOLEAN DEFAULT 0,
ADD COLUMN goal_muscle_gain BOOLEAN DEFAULT 0,
ADD COLUMN goal_reduce_sugar BOOLEAN DEFAULT 0,
ADD COLUMN goal_reduce_cholesterol BOOLEAN DEFAULT 0,
ADD COLUMN goal_improve_kidney_health BOOLEAN DEFAULT 0;

-- Add constraints for smoking status
ALTER TABLE users 
ADD CONSTRAINT chk_smoking_status CHECK (smoking_status IN ('Non-smoker', 'Former smoker', 'Current smoker'));

-- Add constraints for alcohol consumption
ALTER TABLE users 
ADD CONSTRAINT chk_alcohol_consumption CHECK (alcohol_consumption IN ('None', 'Occasional', 'Moderate', 'Heavy'));
