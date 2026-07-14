"""
Comprehensive Test Script for Deep Learning Recommendation System
Tests all major components: data loading, EDA, models, and recommendation engine
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("="*80)
    print("TEST 1: IMPORTS")
    print("="*80)
    
    try:
        import pandas as pd
        print("[OK] pandas imported")
    except ImportError as e:
        print(f"[FAIL] pandas failed: {e}")
        return False
    
    try:
        import numpy as np
        print("[OK] numpy imported")
    except ImportError as e:
        print(f"[FAIL] numpy failed: {e}")
        return False
    
    try:
        import tensorflow as tf
        print("[OK] tensorflow imported")
    except ImportError as e:
        print(f"[FAIL] tensorflow failed: {e}")
        return False
    
    try:
        import sklearn
        print("[OK] sklearn imported")
    except ImportError as e:
        print(f"[FAIL] sklearn failed: {e}")
        return False
    
    try:
        import matplotlib
        print("[OK] matplotlib imported")
    except ImportError as e:
        print(f"[FAIL] matplotlib failed: {e}")
        return False
    
    try:
        import seaborn
        print("[OK] seaborn imported")
    except ImportError as e:
        print(f"[FAIL] seaborn failed: {e}")
        return False
    
    print("\n[OK] All imports successful\n")
    return True


def test_data_loading():
    """Test data loading for all datasets"""
    print("="*80)
    print("TEST 2: DATA LOADING")
    print("="*80)
    
    try:
        import pandas as pd
        
        # Diabetes dataset
        print("\nLoading Diabetes dataset...")
        df_diabetes = pd.read_excel('datasets/diabetes_prediction_dataset.csv.xlsx')
        print(f"[OK] Diabetes: {df_diabetes.shape[0]} rows, {df_diabetes.shape[1]} columns")
        
        # Obesity dataset
        print("\nLoading Obesity dataset...")
        df_obesity = pd.read_excel('datasets/Obesity prediction.csv.xlsx')
        print(f"[OK] Obesity: {df_obesity.shape[0]} rows, {df_obesity.shape[1]} columns")
        
        # Kidney dataset
        print("\nLoading Kidney dataset...")
        df_kidney = pd.read_excel('datasets/kidney_disease.csv.xlsx')
        print(f"[OK] Kidney: {df_kidney.shape[0]} rows, {df_kidney.shape[1]} columns")
        
        # Food dataset (using new cleaned food dataset)
        print("\nLoading Food dataset...")
        df_food = pd.read_csv('datasets/cleaned_dataset.csv')
        print(f"[OK] Food: {df_food.shape[0]} rows, {df_food.shape[1]} columns")
        
        print("\n[OK] All datasets loaded successfully\n")
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Data loading failed: {e}\n")
        return False


def test_recommendation_engine():
    """Test nutrition recommendation engine"""
    print("="*80)
    print("TEST 3: NUTRITION RECOMMENDATION ENGINE")
    print("="*80)
    
    try:
        from recommendation.nutrition_recommender import NutritionRecommender
        
        print("\nInitializing recommender...")
        recommender = NutritionRecommender('datasets/cleaned_dataset.csv')
        print("[OK] Recommender initialized")
        
        print("\nTesting Diabetes recommendations...")
        foods = recommender.recommend_foods('diabetes', 'moderate', top_n=3)
        print(f"[OK] Diabetes recommendations generated")
        
        print("\nTesting Obesity recommendations...")
        foods = recommender.recommend_foods('obesity', 'mild', top_n=3)
        print(f"[OK] Obesity recommendations generated")
        
        print("\nTesting Kidney recommendations...")
        foods = recommender.recommend_foods('kidney', 'severe', top_n=3)
        print(f"[OK] Kidney recommendations generated")
        
        print("\n[OK] Recommendation engine working correctly\n")
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Recommendation engine failed: {e}\n")
        return False


def test_model_data_preprocessing():
    """Test model data preprocessing"""
    print("="*80)
    print("TEST 4: MODEL DATA PREPROCESSING")
    print("="*80)
    
    try:
        from ncf_models.diabetes_dnn import load_and_preprocess_data as load_diabetes
        from ncf_models.obesity_dnn import load_and_preprocess_data as load_obesity
        from ncf_models.kidney_dnn import load_and_preprocess_data as load_kidney
        
        print("\nDiabetes data preprocessing...")
        X_train, X_val, X_test, y_train, y_val, y_test, scaler, le = load_diabetes(
            'datasets/diabetes_prediction_dataset.csv.xlsx'
        )
        print(f"[OK] Diabetes: {X_train.shape[0]} training samples, {len(le.classes_)} classes")
        
        print("\nObesity data preprocessing...")
        X_train, X_val, X_test, y_train, y_val, y_test, scaler, le = load_obesity(
            'datasets/Obesity prediction.csv.xlsx'
        )
        print(f"[OK] Obesity: {X_train.shape[0]} training samples, {len(le.classes_)} classes")
        
        print("\nKidney data preprocessing...")
        X_train, X_val, X_test, y_train, y_val, y_test, scaler, le = load_kidney(
            'datasets/kidney_disease.csv.xlsx'
        )
        print(f"[OK] Kidney: {X_train.shape[0]} training samples, {len(le.classes_)} classes")
        
        print("\n[OK] All model data preprocessing successful\n")
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Model data preprocessing failed: {e}\n")
        return False


def test_model_architecture():
    """Test model architecture building"""
    print("="*80)
    print("TEST 5: MODEL ARCHITECTURE")
    print("="*80)
    
    try:
        from ncf_models.diabetes_dnn import DiabetesDNN
        from ncf_models.obesity_dnn import ObesityDNN
        from ncf_models.kidney_dnn import KidneyDNN
        
        print("\nBuilding Diabetes model...")
        diabetes_model = DiabetesDNN(input_dim=5, num_classes=4)
        diabetes_model.build_model()
        print("[OK] Diabetes model built successfully")
        
        print("\nBuilding Obesity model...")
        obesity_model = ObesityDNN(input_dim=3, num_classes=4)
        obesity_model.build_model()
        print("[OK] Obesity model built successfully")
        
        print("\nBuilding Kidney model...")
        kidney_model = KidneyDNN(input_dim=7, num_classes=3)
        kidney_model.build_model()
        print("[OK] Kidney model built successfully")
        
        print("\n[OK] All model architectures built successfully\n")
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Model architecture test failed: {e}\n")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("DEEP LEARNING RECOMMENDATION SYSTEM - COMPREHENSIVE TEST")
    print("="*80 + "\n")
    
    results = {}
    
    # Run tests
    results['Imports'] = test_imports()
    results['Data Loading'] = test_data_loading()
    results['Recommendation Engine'] = test_recommendation_engine()
    results['Model Preprocessing'] = test_model_data_preprocessing()
    results['Model Architecture'] = test_model_architecture()
    
    # Print summary
    print("="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    for test_name, result in results.items():
        status = "[OK] PASSED" if result else "[FAIL] FAILED"
        print(f"{test_name:30s} : {status}")
    
    # Overall result
    all_passed = all(results.values())
    print("\n" + "="*80)
    if all_passed:
        print("ALL TESTS PASSED [OK]")
    else:
        print("SOME TESTS FAILED [FAIL]")
    print("="*80 + "\n")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
