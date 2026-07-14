import pandas as pd
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from notebooks.eda_utils import comprehensive_eda


def run_kidney_eda():
    """Run EDA for Kidney Disease Dataset"""
    
    # Load dataset
    print("Loading Kidney Disease Dataset...")
    df = pd.read_excel('datasets/kidney_disease.csv.xlsx')
    
    print(f"Dataset Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Run comprehensive EDA
    # Assuming there's a target column - adjust based on actual dataset structure
    # Common kidney disease datasets have 'classification' or 'class' as target
    target_col = None
    possible_targets = ['classification', 'class', 'disease', 'target', 'ckd']
    for col in df.columns:
        if col.lower() in possible_targets:
            target_col = col
            break
    
    comprehensive_eda(df, dataset_name="Kidney Disease Dataset", target_column=target_col)
    
    return df


if __name__ == "__main__":
    kidney_df = run_kidney_eda()
    print("\nKidney Disease EDA completed successfully!")
