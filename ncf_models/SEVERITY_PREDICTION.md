# Severity Prediction Models - Documentation

## Overview

All deep learning models in this project have been updated to predict **disease severity levels** rather than binary disease classification. This change provides more granular predictions that can help in understanding the progression and severity of health conditions.

## Severity Categories

### Diabetes Severity
- **Source**: Original dataset `diabetes_prediction_dataset.csv.xlsx`
- **Levels**: Normal, Mild, Moderate, Severe
- **Distribution** (from dataset):
  - Mild: 37,141 samples
  - Normal: 33,928 samples
  - Moderate: 17,041 samples
  - Severe: 1,953 samples

### Obesity Severity
- **Source**: Original dataset `Obesity prediction.csv.xlsx`
- **Levels**: Normal, Mild, Moderate
- **Note**: Severity levels are derived from BMI categories in the dataset

### Kidney Disease Severity
- **Source**: Original dataset `kidney_disease.csv.xlsx`
- **Levels**: Mild, Moderate, Severe
- **Note**: Some samples may have missing severity values (handled by dropping rows with NaN)

## Important Notes

### Clinical vs. Project-Defined Categories

**All severity categories are from the original datasets and represent the classifications present in the source data.** These are NOT clinical standards and should not be used for medical diagnosis without proper clinical validation.

The severity levels in the datasets may have been defined based on:
- Clinical guidelines at the time of data collection
- Research study protocols
- Data collection methodologies
- Specific medical institution protocols

### Model Changes

#### Diabetes Model (`diabetes_dnn.py`)
- **Before**: Binary classification (Diabetes/No Diabetes)
- **After**: Multi-class classification (4 severity levels)
- **Output**: Softmax probabilities for each severity level
- **Loss**: Sparse Categorical Crossentropy
- **Metrics**: Weighted precision, recall, F1 score

#### Obesity Model (`obesity_dnn.py`)
- **Before**: Auto-detected target column
- **After**: Fixed target to 'severity' column
- **Output**: Softmax probabilities for each severity level
- **Loss**: Sparse Categorical Crossentropy
- **Metrics**: Weighted precision, recall, F1 score

#### Kidney Disease Model (`kidney_dnn.py`)
- **Before**: Auto-detected target column
- **After**: Fixed target to 'severity' column
- **Output**: Softmax probabilities for each severity level
- **Loss**: Sparse Categorical Crossentropy
- **Metrics**: Weighted precision, recall, F1 score

## Feature Selection

All models now exclude both 'disease' and 'severity' columns from features:
- **Features**: All columns except 'disease' and 'severity'
- **Target**: 'severity' column

This ensures the model learns to predict severity based on clinical indicators rather than disease labels.

## Usage Example

```python
import tensorflow as tf
import numpy as np

# Load trained model
model = tf.keras.models.load_model('saved_models/diabetes_model.keras')

# Make predictions
predictions = model.predict(X_test_scaled)

# Get predicted severity class
predicted_classes = np.argmax(predictions, axis=1)

# Get probability for each severity level
severity_probabilities = predictions

# Map back to severity labels
severity_labels = ['Mild', 'Moderate', 'Normal', 'Severe']  # Order depends on label encoder
predicted_severity = [severity_labels[i] for i in predicted_classes]
```

## Evaluation

Models are evaluated using:
- **Accuracy**: Overall prediction accuracy
- **Precision (weighted)**: Accounts for class imbalance
- **Recall (weighted)**: Accounts for class imbalance
- **F1 Score (weighted)**: Harmonic mean of precision and recall
- **Confusion Matrix**: Shows prediction performance per severity level

Weighted metrics are used because severity classes may be imbalanced (e.g., fewer 'Severe' cases than 'Mild').

## Training

Train each model using:

```bash
# Diabetes severity prediction
python models/diabetes_dnn.py

# Obesity severity prediction
python models/obesity_dnn.py

# Kidney disease severity prediction
python models/kidney_dnn.py
```

## Model Outputs

Each model saves:
- **Trained model**: `saved_models/{disease}_model.keras`
- **Architecture JSON**: `saved_models/{disease}_model_architecture.json`
- **Training history plot**: `notebooks/{disease}_training_history.png`
- **Confusion matrix**: `notebooks/{disease}_confusion_matrix.png`

## Disclaimer

**This is a machine learning project for educational and research purposes. The severity predictions are based on dataset classifications and should NOT be used for medical diagnosis or treatment decisions. Always consult qualified healthcare professionals for medical advice.**
