import pandas as pd
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from notebooks.eda_utils import comprehensive_eda


def run_diabetes_eda():
    """Run EDA for Diabetes Dataset"""
    
    # Load dataset
    print("Loading Diabetes Dataset...")
    df = pd.read_excel('datasets/diabetes_prediction_dataset.csv.xlsx')
    
    print(f"Dataset Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Run comprehensive EDA
    # Target columns: 'disease' (Diabetes status) or 'severity' (Severity level)
    comprehensive_eda(df, dataset_name="Diabetes Dataset", target_column="disease")
    
    # Additional analysis for disease vs severity
    print("\n" + "="*60)
    print("ADDITIONAL ANALYSIS: Disease vs Severity")
    print("="*60)
    
    disease_severity = pd.crosstab(df['disease'], df['severity'])
    print("\nDisease vs Severity Cross-tabulation:")
    print(disease_severity)
    
    return df


if __name__ == "__main__":
    diabetes_df = run_diabetes_eda()
    print("\nDiabetes EDA completed successfully!")
