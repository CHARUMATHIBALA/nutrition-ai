# Deep Learning Recommendation System

A comprehensive health prediction and nutrition recommendation system using deep learning models and nutrient-based food scoring.

## Project Structure

```
DeepLearningRecommendationSystem/
├── datasets/                 # Health and nutrition datasets
├── models/                   # Deep learning models for disease severity prediction
├── notebooks/                # Exploratory Data Analysis (EDA) scripts
├── recommendation/           # Nutrition scoring recommendation engine
├── utils/                    # Utility functions
├── saved_models/             # Trained model checkpoints
└── test_project.py          # Comprehensive test suite
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- tensorflow>=2.10
- pandas
- numpy
- scikit-learn
- matplotlib
- seaborn
- openpyxl

### 2. Test the Project

Run the comprehensive test suite to verify everything is working:

```bash
python test_project.py
```

This will test:
- All library imports
- Data loading for all datasets
- Nutrition recommendation engine
- Model data preprocessing
- Model architecture building

## How to Run Each Component

### A. Exploratory Data Analysis (EDA)

Run EDA for individual datasets:

```bash
# Diabetes dataset EDA
python notebooks/eda_diabetes.py

# Kidney disease dataset EDA
python notebooks/eda_kidney.py

# Obesity dataset EDA
python notebooks/eda_obesity.py

# Indian food nutrition dataset EDA
python notebooks/eda_food.py
```

Run EDA for all datasets at once:

```bash
python notebooks/run_all_eda.py
```

**Output:** High-resolution PNG visualizations saved in `notebooks/` directory:
- Distribution plots
- Boxplots
- Correlation heatmaps
- Confusion matrices
- Outlier visualizations

### B. Train Deep Learning Models

Train individual disease severity prediction models:

```bash
# Diabetes severity prediction model
python models/diabetes_dnn.py

# Obesity severity prediction model
python models/obesity_dnn.py

# Kidney disease severity prediction model
python models/kidney_dnn.py
```

**Output:**
- Trained models saved as `.keras` files in `saved_models/`
- Model architecture JSON files
- Training history plots
- Confusion matrices
- Evaluation metrics (accuracy, precision, recall, F1 score)

### C. Nutrition Recommendation Engine

Run the nutrition recommender demo:

```bash
python recommendation/nutrition_recommender.py
```

Run specific examples:

```bash
python recommendation/example_usage.py
```

**Output:** Top-N recommended foods based on disease type and severity

### D. Data Preprocessing

Preprocess datasets for model training:

```bash
python datasets/preprocess_diabetes.py
```

**Output:** Processed CSV files with:
- Duplicates removed
- Missing values handled
- Categorical variables encoded
- Numeric columns normalized

## Usage Examples

### 1. Get Food Recommendations

```python
from recommendation.nutrition_recommender import NutritionRecommender

# Initialize recommender
recommender = NutritionRecommender('datasets/Indian_Food_Nutrition_Processed.csv')

# Get Top-10 recommendations for diabetes (moderate severity)
top_foods = recommender.recommend_foods(
    disease='diabetes',
    severity='moderate',
    top_n=10
)

# Compare specific foods
comparison = recommender.compare_foods(
    food_names=['Rice', 'Dal', 'Roti'],
    disease='diabetes',
    severity='moderate'
)
```

### 2. Load and Use Trained Models

```python
import tensorflow as tf
import numpy as np

# Load trained diabetes model
model = tf.keras.models.load_model('saved_models/diabetes_model.keras')

# Make predictions
predictions = model.predict(X_test_scaled)
predicted_classes = np.argmax(predictions, axis=1)
```

### 3. Run EDA Programmatically

```python
from notebooks.eda_utils import comprehensive_eda
import pandas as pd

# Load dataset
df = pd.read_excel('datasets/diabetes_prediction_dataset.csv.xlsx')

# Run comprehensive EDA
comprehensive_eda(df, dataset_name="Diabetes Dataset", target_column="severity")
```

## Model Information

### Diabetes Severity Prediction
- **Input Features:** age, gender, bmi, HbA1c, blood glucose
- **Output:** 4 severity levels (Normal, Mild, Moderate, Severe)
- **Architecture:** 4-layer DNN (128→64→32→16→4)
- **Loss:** Sparse Categorical Crossentropy
- **Metrics:** Accuracy, Precision, Recall, F1 Score

### Obesity Severity Prediction
- **Input Features:** age, gender, bmi
- **Output:** 4 severity levels (Normal, Mild, Moderate, Severe)
- **Architecture:** 4-layer DNN (128→64→32→16→4)
- **Loss:** Sparse Categorical Crossentropy
- **Metrics:** Accuracy, Precision, Recall, F1 Score

### Kidney Disease Severity Prediction
- **Input Features:** age, gender, bmi, sodium, potassium, BloodPressure, SerumCreatinine
- **Output:** 3 severity levels (Mild, Moderate, Severe)
- **Architecture:** 4-layer DNN (128→64→32→16→3)
- **Loss:** Sparse Categorical Crossentropy
- **Metrics:** Accuracy, Precision, Recall, F1 Score

## Nutrition Recommendation Engine

### Supported Diseases
- Diabetes
- Obesity
- Kidney Disease

### Severity Levels
- Normal
- Mild
- Moderate
- Severe

### Nutrient Weights
The system uses disease-specific and severity-specific nutrient weights:
- **Positive weights:** Nutrients to maximize (beneficial)
- **Negative weights:** Nutrients to minimize (harmful)

Example weights for Diabetes (Moderate):
- Sugar: -0.6 (minimize)
- Fiber: +0.5 (maximize)
- Carbohydrates: -0.5 (minimize)
- Protein: +0.4 (maximize)

## Datasets

### Health Datasets
- `diabetes_prediction_dataset.csv.xlsx` - 90,063 samples
- `Obesity prediction.csv.xlsx` - 1,959 samples
- `kidney_disease.csv.xlsx` - 399 samples

### Nutrition Dataset
- `Indian_Food_Nutrition_Processed.csv` - 1,014 Indian food items with nutritional data

## Important Notes

### Clinical Disclaimer
**This is a machine learning project for educational and research purposes only. The predictions and recommendations should NOT be used for medical diagnosis or treatment decisions. Always consult qualified healthcare professionals for medical advice.**

### Severity Categories
All severity categories are derived from the original datasets and represent the classifications present in the source data. These are NOT clinical standards.

## Troubleshooting

### Import Errors
If you encounter import errors, ensure all dependencies are installed:
```bash
pip install tensorflow pandas numpy scikit-learn matplotlib seaborn openpyxl
```

### File Encoding Issues
The food dataset uses Latin-1 encoding. The recommender handles this automatically, but if you load it manually:
```python
df = pd.read_csv('datasets/Indian_Food_Nutrition_Processed.csv', encoding='latin1')
```

### TensorFlow Warnings
You may see oneDNN optimization warnings. These are normal and don't affect functionality:
```
To disable: set TF_ENABLE_ONEDNN_OPTS=0 environment variable
```

## Project Summary

This project provides:
1. **Exploratory Data Analysis** - Comprehensive EDA for health and nutrition datasets
2. **Deep Learning Models** - DNN models for disease severity prediction
3. **Nutrition Recommendations** - Food ranking based on disease and severity
4. **Data Preprocessing** - Automated data cleaning and preprocessing
5. **Comprehensive Testing** - Full test suite to verify functionality

## Next Steps

1. Run `python test_project.py` to verify everything works
2. Run EDA to understand your datasets: `python notebooks/run_all_eda.py`
3. Train models: `python models/diabetes_dnn.py` (and others)
4. Use the recommendation engine: `python recommendation/nutrition_recommender.py`

## Support

For issues or questions, refer to the individual README files in each directory:
- `datasets/README.md` - Data preprocessing
- `models/README.md` - Model details
- `notebooks/README.md` - EDA information
- `recommendation/README.md` - Recommendation engine details
