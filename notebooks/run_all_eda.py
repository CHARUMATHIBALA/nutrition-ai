"""
Master script to run EDA for all datasets
"""
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notebooks.eda_diabetes import run_diabetes_eda
from notebooks.eda_kidney import run_kidney_eda
from notebooks.eda_obesity import run_obesity_eda
from notebooks.eda_food import run_food_eda


def main():
    """Run EDA for all datasets"""
    
    print("="*80)
    print("RUNNING COMPREHENSIVE EDA FOR ALL DATASETS")
    print("="*80)
    
    datasets = [
        ("Diabetes", run_diabetes_eda),
        ("Kidney Disease", run_kidney_eda),
        ("Obesity", run_obesity_eda),
        ("Indian Food Nutrition", run_food_eda)
    ]
    
    results = {}
    
    for name, eda_function in datasets:
        print(f"\n\n{'#'*80}")
        print(f"# STARTING EDA FOR: {name.upper()}")
        print(f"{'#'*80}\n")
        
        try:
            df = eda_function()
            results[name] = {"status": "success", "shape": df.shape}
            print(f"\n✓ {name} EDA completed successfully!")
        except Exception as e:
            results[name] = {"status": "failed", "error": str(e)}
            print(f"\n✗ {name} EDA failed with error: {e}")
    
    # Print summary
    print("\n\n" + "="*80)
    print("EDA SUMMARY")
    print("="*80)
    
    for name, result in results.items():
        status = "✓ SUCCESS" if result["status"] == "success" else "✗ FAILED"
        print(f"{name:30s} : {status}")
        if result["status"] == "success":
            print(f"{'':30s}   Shape: {result['shape']}")
        else:
            print(f"{'':30s}   Error: {result['error']}")
    
    print("\n" + "="*80)
    print("ALL EDA ANALYSES COMPLETED")
    print("="*80)


if __name__ == "__main__":
    main()
