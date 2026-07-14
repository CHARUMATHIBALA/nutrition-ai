import pandas as pd
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from notebooks.eda_utils import comprehensive_eda


def run_food_eda():
    """Run EDA for Indian Food Nutrition Dataset"""
    
    # Load dataset
    print("Loading Indian Food Nutrition Dataset...")
    df = pd.read_csv('datasets/Indian_Food_Nutrition_Processed.csv')
    
    print(f"Dataset Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Run comprehensive EDA
    # For food dataset, we might analyze by food categories or nutritional metrics
    # Adjust target column based on your analysis needs
    target_col = None
    possible_targets = ['food_category', 'category', 'food_group', 'type']
    for col in df.columns:
        if col.lower() in possible_targets:
            target_col = col
            break
    
    comprehensive_eda(df, dataset_name="Indian Food Nutrition Dataset", target_column=target_col)
    
    # Additional nutrition-specific analysis
    print("\n" + "="*60)
    print("ADDITIONAL NUTRITION ANALYSIS")
    print("="*60)
    
    # Identify nutritional columns (common nutrition columns)
    nutrition_cols = [col for col in df.columns if any(keyword in col.lower() 
                      for keyword in ['calories', 'protein', 'carbs', 'fat', 'fiber', 
                                     'sugar', 'sodium', 'vitamin', 'mineral'])]
    
    if nutrition_cols:
        print(f"\nNutritional columns found: {nutrition_cols}")
        print("\nNutritional Statistics:")
        print(df[nutrition_cols].describe())
        
        # Find top foods by calories
        if 'calories' in df.columns or 'Calories' in df.columns:
            cal_col = 'calories' if 'calories' in df.columns else 'Calories'
            print(f"\nTop 10 foods by {cal_col}:")
            top_calories = df.nlargest(10, cal_col)
            print(top_calories[[col for col in df.columns if col in [cal_col, 'name', 'food', 'item'] or col in nutrition_cols[:3]]])
    
    return df


if __name__ == "__main__":
    food_df = run_food_eda()
    print("\nIndian Food Nutrition EDA completed successfully!")
