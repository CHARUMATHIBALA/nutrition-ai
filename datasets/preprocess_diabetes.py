import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import os


def preprocess_diabetes_dataset(input_path, output_path=None):
    """
    Preprocess diabetes dataset with the following steps:
    1. Remove duplicates
    2. Handle missing values
    3. Encode categorical variables
    4. Normalize numeric columns
    5. Save processed dataset
    
    Parameters:
    -----------
    input_path : str
        Path to the input dataset (CSV or Excel file)
    output_path : str, optional
        Path to save the processed dataset. If None, saves to 'processed_' + input filename
    
    Returns:
    --------
    pd.DataFrame : Processed dataset
    dict : Dictionary containing preprocessing artifacts (scalers, encoders)
    """
    
    # Load dataset (support both CSV and Excel)
    print(f"Loading dataset from {input_path}...")
    if input_path.endswith('.xlsx') or input_path.endswith('.xls'):
        df = pd.read_excel(input_path)
    else:
        df = pd.read_csv(input_path)
    
    print(f"Original dataset shape: {df.shape}")
    
    # 1. Remove duplicates
    print("\nRemoving duplicates...")
    initial_rows = len(df)
    df = df.drop_duplicates()
    duplicates_removed = initial_rows - len(df)
    print(f"Removed {duplicates_removed} duplicate rows")
    print(f"Dataset shape after removing duplicates: {df.shape}")
    
    # 2. Handle missing values
    print("\nHandling missing values...")
    missing_before = df.isnull().sum().sum()
    print(f"Total missing values before handling: {missing_before}")
    
    # Separate numeric and categorical columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    print(f"Numeric columns: {numeric_cols}")
    print(f"Categorical columns: {categorical_cols}")
    
    # Fill missing values for numeric columns with median
    for col in numeric_cols:
        if df[col].isnull().sum() > 0:
            median_value = df[col].median()
            df[col].fillna(median_value, inplace=True)
            print(f"  Filled missing values in '{col}' with median: {median_value}")
    
    # Fill missing values for categorical columns with mode
    for col in categorical_cols:
        if df[col].isnull().sum() > 0:
            mode_value = df[col].mode()[0]
            df[col].fillna(mode_value, inplace=True)
            print(f"  Filled missing values in '{col}' with mode: {mode_value}")
    
    missing_after = df.isnull().sum().sum()
    print(f"Total missing values after handling: {missing_after}")
    
    # 3. Encode categorical variables
    print("\nEncoding categorical variables...")
    label_encoders = {}
    
    for col in categorical_cols:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].astype(str))
        label_encoders[col] = le
        print(f"  Encoded '{col}' with {len(le.classes_)} unique values")
        print(f"    Classes: {le.classes_}")
    
    # 4. Normalize numeric columns
    print("\nNormalizing numeric columns...")
    scaler = StandardScaler()
    
    if numeric_cols:
        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        print(f"  Normalized {len(numeric_cols)} numeric columns using StandardScaler")
    
    # Store preprocessing artifacts
    preprocessing_artifacts = {
        'scaler': scaler,
        'label_encoders': label_encoders,
        'numeric_cols': numeric_cols,
        'categorical_cols': categorical_cols
    }
    
    # 5. Save processed dataset
    if output_path is None:
        base_dir = os.path.dirname(input_path)
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)
        output_path = os.path.join(base_dir, f"processed_{name}.csv")
    
    df.to_csv(output_path, index=False)
    print(f"\nProcessed dataset saved to: {output_path}")
    print(f"Final dataset shape: {df.shape}")
    
    # Display dataset info
    print("\nDataset Info:")
    print(df.info())
    
    print("\nFirst 5 rows of processed dataset:")
    print(df.head())
    
    print("\nSummary statistics:")
    print(df.describe())
    
    return df, preprocessing_artifacts


def split_dataset(df, target_column, test_size=0.2, random_state=42):
    """
    Split dataset into training and testing sets
    
    Parameters:
    -----------
    df : pd.DataFrame
        Processed dataset
    target_column : str
        Name of the target column
    test_size : float
        Proportion of dataset for testing (default: 0.2)
    random_state : int
        Random seed for reproducibility (default: 42)
    
    Returns:
    --------
    X_train, X_test, y_train, y_test : Split datasets
    """
    
    X = df.drop(columns=[target_column])
    y = df[target_column]
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    
    print(f"\nDataset split:")
    print(f"  Training set: {X_train.shape}")
    print(f"  Testing set: {X_test.shape}")
    
    return X_train, X_test, y_train, y_test


if __name__ == "__main__":
    # Example usage for diabetes dataset
    input_file = "diabetes_prediction_dataset.csv.xlsx"
    
    # Preprocess the dataset
    processed_df, artifacts = preprocess_diabetes_dataset(input_file)
    
    # If you want to split for training (uncomment and specify target)
    # target_col = "disease"  # or "severity" depending on your prediction goal
    # X_train, X_test, y_train, y_test = split_dataset(processed_df, target_col)
    
    print("\nPreprocessing completed successfully!")
