# Deep Learning Models

This directory contains deep learning models for health prediction tasks.

## Models Overview

**Note**: All models predict **severity levels** rather than binary disease classification. The severity categories are derived from the original datasets and represent the severity classifications present in the source data.

### 1. Diabetes Severity Prediction Model
**File**: `diabetes_dnn.py`
**Output**: `saved_models/diabetes_model.keras`
**Type**: Multi-class classification (severity levels)
**Severity Levels**: Normal, Mild, Moderate, Severe (from dataset)

### 2. Obesity Severity Prediction Model
**File**: `obesity_dnn.py`
**Output**: `saved_models/obesity_model.keras`
**Type**: Multi-class classification (severity levels)
**Severity Levels**: Normal, Mild, Moderate (from dataset)

### 3. Kidney Disease Severity Prediction Model
**File**: `kidney_dnn.py`
**Output**: `saved_models/kidney_model.keras`
**Type**: Multi-class classification (severity levels)
**Severity Levels**: Mild, Moderate, Severe (from dataset)

---

## Diabetes Severity Prediction Model

### File: `diabetes_dnn.py`

A comprehensive Deep Neural Network for diabetes severity prediction using TensorFlow/Keras.

### Features

- **Model Architecture**: 4-layer DNN with batch normalization and dropout
- **Data Preprocessing**: 
  - Automatic train-validation-test split (80-10-10 stratified)
  - StandardScaler for feature normalization
  - Label encoding for categorical variables
- **Training Features**:
  - Early stopping (patience=15)
  - Model checkpointing (saves best model)
  - Learning rate reduction on plateau
  - Custom metrics (accuracy, precision, recall, AUC)
- **Evaluation Metrics**:
  - Accuracy, Precision, Recall, F1 Score (weighted for multi-class)
  - Confusion Matrix with visualization
  - Classification Report
- **Visualizations**:
  - Training history (loss, accuracy, precision, recall)
  - Confusion Matrix heatmap

### Model Architecture

```
Input Layer (n_features)
    ↓
Dense (128 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (64 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (32 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (16 units, ReLU)
    ↓
Dense (n_classes, Softmax) - Output
```

### Usage

#### Train the model

```bash
python models/diabetes_dnn.py
```

#### Load and use the trained model

```python
import tensorflow as tf
from models.diabetes_dnn import load_and_preprocess_data

# Load saved model
model = tf.keras.models.load_model('saved_models/diabetes_model.keras')

# Make predictions
predictions = model.predict(X_test_scaled)
```

### Output Files

- **Model**: `saved_models/diabetes_model.keras` - Trained Keras model
- **Architecture**: `saved_models/diabetes_model_architecture.json` - Model architecture JSON
- **Visualizations** (saved in `notebooks/`):
  - `diabetes_training_history.png`
  - `diabetes_confusion_matrix.png`

### Hyperparameters

- **Optimizer**: Adam (learning_rate=0.001)
- **Loss**: Sparse Categorical Crossentropy
- **Batch Size**: 32
- **Max Epochs**: 100
- **Early Stopping Patience**: 15
- **Dropout Rate**: 0.3
- **Hidden Units**: [128, 64, 32]

### Dataset

Uses `datasets/diabetes_prediction_dataset.csv.xlsx`
- **Features**: age, gender, bmi, HbA1c, blood glucose
- **Target**: severity (Normal, Mild, Moderate, Severe)
- **Note**: Severity levels are from the original dataset

### Customization

Modify parameters in the `main()` function:

```python
# Change model architecture
diabetes_dnn.build_model(hidden_units=[256, 128, 64], dropout_rate=0.4)

# Change training parameters
diabetes_dnn.train(
    X_train, y_train, X_val, y_val,
    epochs=200,
    batch_size=64,
    early_stopping_patience=20
)
```

### Dependencies

- tensorflow>=2.10
- pandas
- numpy
- scikit-learn
- matplotlib
- seaborn
- openpyxl

---

## Obesity Severity Prediction Model

### File: `obesity_dnn.py`

A comprehensive Deep Neural Network for obesity severity prediction using TensorFlow/Keras.

### Features

- **Model Architecture**: 4-layer DNN with batch normalization and dropout
- **Data Preprocessing**: 
  - Automatic train-validation-test split (80-10-10 stratified)
  - StandardScaler for feature normalization
  - Label encoding for categorical variables
- **Training Features**:
  - Early stopping (patience=15)
  - Model checkpointing (saves best model)
  - Learning rate reduction on plateau
  - Custom metrics (accuracy, precision, recall)
- **Evaluation Metrics**:
  - Accuracy, Precision, Recall, F1 Score (weighted)
  - Confusion Matrix with visualization
  - Classification Report
- **Visualizations**:
  - Training history (loss, accuracy, precision, recall)
  - Confusion Matrix heatmap

### Model Architecture

```
Input Layer (n_features)
    ↓
Dense (128 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (64 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (32 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (16 units, ReLU)
    ↓
Dense (n_classes, Softmax) - Output
```

### Usage

#### Train the model

```bash
python models/obesity_dnn.py
```

#### Load and use the trained model

```python
import tensorflow as tf

# Load saved model
model = tf.keras.models.load_model('saved_models/obesity_model.keras')

# Make predictions
predictions = model.predict(X_test_scaled)
predicted_classes = np.argmax(predictions, axis=1)
```

### Output Files

- **Model**: `saved_models/obesity_model.keras` - Trained Keras model
- **Architecture**: `saved_models/obesity_model_architecture.json` - Model architecture JSON
- **Visualizations** (saved in `notebooks/`):
  - `obesity_training_history.png`
  - `obesity_confusion_matrix.png`

### Hyperparameters

- **Optimizer**: Adam (learning_rate=0.001)
- **Loss**: Sparse Categorical Crossentropy
- **Batch Size**: 32
- **Max Epochs**: 100
- **Early Stopping Patience**: 15
- **Dropout Rate**: 0.3
- **Hidden Units**: [128, 64, 32]

### Dataset

Uses `datasets/Obesity prediction.csv.xlsx`
- **Features**: age, gender, bmi
- **Target**: severity (Normal, Mild, Moderate)
- **Note**: Severity levels are from the original dataset

---

## Kidney Disease Severity Prediction Model

### File: `kidney_dnn.py`

A comprehensive Deep Neural Network for kidney disease severity prediction using TensorFlow/Keras.

### Features

- **Model Architecture**: 4-layer DNN with batch normalization and dropout
- **Data Preprocessing**: 
  - Automatic train-validation-test split (80-10-10 stratified)
  - StandardScaler for feature normalization
  - Label encoding for categorical variables
- **Training Features**:
  - Early stopping (patience=15)
  - Model checkpointing (saves best model)
  - Learning rate reduction on plateau
  - Custom metrics (accuracy, precision, recall)
- **Evaluation Metrics**:
  - Accuracy, Precision, Recall, F1 Score (weighted)
  - Confusion Matrix with visualization
  - Classification Report
- **Visualizations**:
  - Training history (loss, accuracy, precision, recall)
  - Confusion Matrix heatmap

### Model Architecture

```
Input Layer (n_features)
    ↓
Dense (128 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (64 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (32 units, ReLU) + BatchNorm + Dropout(0.3)
    ↓
Dense (16 units, ReLU)
    ↓
Dense (n_classes, Softmax) - Output
```

### Usage

#### Train the model

```bash
python models/kidney_dnn.py
```

#### Load and use the trained model

```python
import tensorflow as tf

# Load saved model
model = tf.keras.models.load_model('saved_models/kidney_model.keras')

# Make predictions
predictions = model.predict(X_test_scaled)
predicted_classes = np.argmax(predictions, axis=1)
```

### Output Files

- **Model**: `saved_models/kidney_model.keras` - Trained Keras model
- **Architecture**: `saved_models/kidney_model_architecture.json` - Model architecture JSON
- **Visualizations** (saved in `notebooks/`):
  - `kidney_training_history.png`
  - `kidney_confusion_matrix.png`

### Hyperparameters

- **Optimizer**: Adam (learning_rate=0.001)
- **Loss**: Sparse Categorical Crossentropy
- **Batch Size**: 32
- **Max Epochs**: 100
- **Early Stopping Patience**: 15
- **Dropout Rate**: 0.3
- **Hidden Units**: [128, 64, 32]

### Dataset

Uses `datasets/kidney_disease.csv.xlsx`
- **Features**: age, gender, bmi, sodium, potassium, BloodPressure, SerumCreatinine
- **Target**: severity (Mild, Moderate, Severe)
- **Note**: Severity levels are from the original dataset

---

## Training All Models

To train all models sequentially:

```bash
python models/diabetes_dnn.py
python models/obesity_dnn.py
python models/kidney_dnn.py
```
