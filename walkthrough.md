# Walkthrough - Phase 1: Dataset Engineering

This document provides a comprehensive summary of the changes, implementation details, folder structure, validation results, and execution guides for **Phase 1: Dataset Engineering** of the Personalized Nutrition and Exercise Recommendation System.

---

## 1. Folder Structure

The relevant files for Phase 1 are located in the following directories in the workspace:

```
d:\DeepLearningRecommendationSystem\
├── backend/
│   └── app.py (updated to point to datasets/cleaned_dataset.csv)
├── datasets/
│   ├── Indian_Food_Nutrition_Processed.csv (raw input)
│   ├── Obesity prediction.csv.xlsx (raw input)
│   ├── diabetes_prediction_dataset.csv.xlsx (raw input)
│   ├── kidney_disease.csv.xlsx (raw input)
│   ├── dataset_engineering.py [NEW] - Main pipeline script
│   ├── cleaned_dataset.csv [NEW] - Cleaned and engineered food dataset
│   └── cleaned_disease_dataset.csv [NEW] - Merged and target-synthesized patient cohort
├── recommendation/
│   └── recommendation.py (updated test example path)
├── verify_phase1.py [NEW] - Automated test validation suite
└── walkthrough.md [NEW] - Documentation of Phase 1
```

---

## 2. Explanation of Every Generated File

1. **[dataset_engineering.py](file:///d:/DeepLearningRecommendationSystem/datasets/dataset_engineering.py)**
   - **Role**: Contains the core logic for the dataset engineering pipeline.
   - **Details**:
     - *Food Pipeline*: Loads `Indian_Food_Nutrition_Processed.csv`, removes duplicates, renames/standardizes column names, fixes encoding issues, renames Folate to standard `Folate (µg)`, and imputes missing Vitamin C and Folate using column medians.
     - *Feature Engineering*: Calculates energy density, macronutrient ratios (protein, carb, fat portions), and densities. Generates 15 dietary/lifestyle tags (`vegan`, `vegetarian`, `gluten_free`, `diabetic_friendly`, etc.).
     - *Clinical Pipeline*: Cleans and standardizes the Obesity, Diabetes, and Kidney Disease cohorts into a single dataframe of 92,414 records.
     - *Clinical Imputation*: Fills missing Kidney severity values using Serum Creatinine ranges.
     - *Nutrient Target Synthesis*: Estimates heights and weights for patient records from BMI and gender, calculates BMR using the Mifflin-St Jeor equation, and applies adjusted target limits (calories, carbs, protein, fat, sodium, and sugar caps) depending on the patient's disease type and severity.
     - *Logging*: Leverages standard Python `logging` for progress and exception tracking.

2. **[cleaned_dataset.csv](file:///d:/DeepLearningRecommendationSystem/datasets/cleaned_dataset.csv)**
   - **Role**: Processed food nutrition database (1,014 items, 36 columns).
   - **Details**: Serves as the primary food index containing newly engineered ratios, densities, and binary classification tags (e.g. `diabetic_friendly`, `kidney_friendly`, etc.).

3. **[cleaned_disease_dataset.csv](file:///d:/DeepLearningRecommendationSystem/datasets/cleaned_disease_dataset.csv)**
   - **Role**: Consolidated, multi-cohort clinical cohort dataset (92,414 patient records, 20 columns).
   - **Details**: Standardizes demographics, resolves severity, and appends custom nutritional boundaries based on patient diagnostic markers.

4. **[verify_phase1.py](file:///d:/DeepLearningRecommendationSystem/verify_phase1.py)**
   - **Role**: Automated verification and quality control suite.
   - **Details**: Performs assertions on row counts, duplicate keys, null states, columns, and caloric/macronutrient math validity. Logs a complete report.

5. **[walkthrough.md](file:///d:/DeepLearningRecommendationSystem/walkthrough.md)**
   - **Role**: High-level deliverable documentation of the phase.

---

## 3. Validation Report

Running `verify_phase1.py` executes a series of tests to confirm data integrity. The console log report is as follows:

```
================================================================================
PHASE 1 DATASET VALIDATION REPORT
================================================================================

[PART 1] Verifying Food Nutrition Dataset...
  [OK] No duplicate food records. Total items: 1,014
  [OK] No missing Vitamin C values (imputed successfully).
  [OK] No missing Folate values (imputed successfully).
  [OK] Folate column name and unit standardisation correct ('Folate (µg)').
  [OK] All 15 engineered dietary and health lifestyle tags exist in columns.
  [OK] Tag criteria logic verification succeeded.

[PART 2] Verifying Merged Clinical Dataset...
  [OK] No missing severity values (kidney severity successfully imputed).
  [OK] Patient gender values successfully standardized to 'Male' and 'Female'.
  [OK] Calorie targets within safe clinical boundaries: [1203.38, 4992.10] kcal.
  [OK] Macronutrient targets sum matching test passed (max delta: 0.08000 kcal).
  [OK] Age and BMI numeric values properly formatted and typed.

================================================================================
VERIFICATION STATUS: ALL TESTS PASSED! DATA PREPARATION SUCCESSFUL.
================================================================================
```

---

## 4. Summary of Improvements

- **100% Quality & Completeness**: Missing food values (Vitamin C, Folate) and clinical severity values are fully resolved via median imputations and creatinine range rules.
- **Macronutrient Balance Integrity**: The synthesized patient targets adhere to thermodynamic laws: `Carbs_g * 4 + Protein_g * 4 + Fat_g * 9` matches calculated target calories within a tiny float tolerance.
- **Dietary & Lifestyle Tags**: Support for vegetarian, vegan, and gluten-free diets added to food items via advanced string and keyword parsing, in addition to standard low-carb, low-sodium, high-protein, and disease-suitability metrics.
- **Backward Compatibility**: Switch to `cleaned_dataset.csv` preserves all original food columns, enabling existing neural collaborative filtering (NCF) and hybrid recommendation logic to run without API changes.

---

## 5. Ready-To-Run Integration

### Execute the Pipeline
To re-run the pipeline from scratch and regenerate the datasets, execute:
```bash
venv/Scripts/python.exe datasets/dataset_engineering.py
```

### Validate the Outputs
To execute the automated validation suite and view the quality report:
```bash
venv/Scripts/python.exe verify_phase1.py
```

### Run Comprehensive Tests
To run the full system tests:
```bash
venv/Scripts/python.exe test_project.py
```
All components are fully validated and ready for Phase 2.
