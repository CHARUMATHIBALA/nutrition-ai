# Diabetes Dataset Preprocessing

This directory contains preprocessing scripts for the diabetes dataset.

## Files

- `preprocess_diabetes.py` - Main preprocessing script

## Usage

1. Place your raw diabetes dataset (CSV file) in this directory
2. Update the `input_csv` variable in `preprocess_diabetes.py` with your filename
3. Run the script:

```bash
python datasets/preprocess_diabetes.py
```

## Preprocessing Steps

The script performs the following operations:

1. **Remove duplicates** - Eliminates duplicate rows from the dataset
2. **Handle missing values** - Fills missing numeric values with median, categorical with mode
3. **Encode categorical variables** - Uses LabelEncoder for categorical columns
4. **Normalize numeric columns** - Applies StandardScaler (z-score normalization)
5. **Save processed dataset** - Outputs a new CSV file with "processed_" prefix

## Output

- Processed dataset saved as `processed_<original_filename>.csv`
- Preprocessing artifacts returned (scalers, encoders) for use in model training

## Example

```python
from datasets.preprocess_diabetes import preprocess_diabetes_dataset, split_dataset

# Preprocess
df, artifacts = preprocess_diabetes_dataset("diabetes_raw.csv")

# Split for training
X_train, X_test, y_train, y_test = split_dataset(df, "outcome")
```
