"""
Example usage of the Nutrition Recommendation Engine
"""
from recommendation.nutrition_recommender import NutritionRecommender


def example_basic_recommendations():
    """Basic example: Get food recommendations for different conditions"""
    
    # Initialize recommender
    recommender = NutritionRecommender('datasets/Indian_Food_Nutrition_Processed.csv')
    
    print("="*80)
    print("NUTRITION RECOMMENDATION ENGINE - BASIC EXAMPLES")
    print("="*80)
    
    # Example 1: Diabetes - Moderate
    print("\n--- Diabetes (Moderate) Recommendations ---")
    diabetes_foods = recommender.recommend_foods(
        disease='diabetes',
        severity='moderate',
        top_n=5
    )
    
    # Example 2: Obesity - Mild
    print("\n--- Obesity (Mild) Recommendations ---")
    obesity_foods = recommender.recommend_foods(
        disease='obesity',
        severity='mild',
        top_n=5
    )
    
    # Example 3: Kidney Disease - Severe
    print("\n--- Kidney Disease (Severe) Recommendations ---")
    kidney_foods = recommender.recommend_foods(
        disease='kidney',
        severity='severe',
        top_n=5
    )


def example_food_comparison():
    """Example: Compare specific foods"""
    
    recommender = NutritionRecommender('datasets/Indian_Food_Nutrition_Processed.csv')
    
    print("\n" + "="*80)
    print("FOOD COMPARISON EXAMPLE")
    print("="*80)
    
    # Compare common Indian foods
    foods_to_compare = ['Rice', 'Dal', 'Roti', 'Vegetable']
    
    comparison = recommender.compare_foods(
        food_names=foods_to_compare,
        disease='diabetes',
        severity='moderate'
    )


def example_all_severities():
    """Example: Compare recommendations across all severity levels for one disease"""
    
    recommender = NutritionRecommender('datasets/Indian_Food_Nutrition_Processed.csv')
    
    print("\n" + "="*80)
    print("DIABETES RECOMMENDATIONS ACROSS SEVERITY LEVELS")
    print("="*80)
    
    severities = ['normal', 'mild', 'moderate', 'severe']
    
    for severity in severities:
        print(f"\n--- Diabetes ({severity.capitalize()}) Top 3 ---")
        foods = recommender.recommend_foods(
            disease='diabetes',
            severity=severity,
            top_n=3
        )


def example_view_weights():
    """Example: View nutrient weights for reference"""
    
    recommender = NutritionRecommender('datasets/Indian_Food_Nutrition_Processed.csv')
    
    print("\n" + "="*80)
    print("NUTRIENT WEIGHTS REFERENCE")
    print("="*80)
    
    diseases = ['diabetes', 'obesity', 'kidney']
    severities = ['mild', 'moderate', 'severe']
    
    for disease in diseases:
        print(f"\n{disease.upper()} Nutrient Weights:")
        print("-" * 60)
        for severity in severities:
            weights = recommender.get_nutrient_weights(disease, severity)
            print(f"\n{severity.capitalize()}:")
            for nutrient, weight in weights.items():
                sign = "+" if weight > 0 else ""
                print(f"  {nutrient:15s}: {sign}{weight:.1f}")


if __name__ == "__main__":
    # Run all examples
    example_basic_recommendations()
    example_food_comparison()
    example_all_severities()
    example_view_weights()
    
    print("\n" + "="*80)
    print("ALL EXAMPLES COMPLETED")
    print("="*80)
