import pandas as pd
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from notebooks.eda_utils import comprehensive_eda


def run_obesity_eda():
    """Run EDA for Obesity Dataset"""
    
    # Load dataset
    print("Loading Obesity Dataset...")
    df = pd.read_excel('datasets/Obesity prediction.csv.xlsx')
    
    print(f"Dataset Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Run comprehensive EDA
    # Assuming there's a target column - adjust based on actual dataset structure
    # Common obesity datasets have 'obesity_level', 'class', 'nobeyesdad' as target
    target_col = None
    possible_targets = ['obesity_level', 'class', 'nobeyesdad', 'obesity', 'target']
    for col in df.columns:
        if col.lower() in possible_targets:
            target_col = col
            break
    
    comprehensive_eda(df, dataset_name="Obesity Dataset", target_column=target_col)
    
    return df


if __name__ == "__main__":
    obesity_df = run_obesity_eda()
    print("\nObesity EDA completed successfully!")
