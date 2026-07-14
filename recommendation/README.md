# Nutrition Scoring Recommendation Engine

A Python-based recommendation system that ranks foods based on disease type and severity using weighted nutrient scoring.

## Overview

The Nutrition Recommender analyzes food nutrition data and provides personalized food recommendations based on:
- **Disease Type**: Diabetes, Obesity, Kidney Disease
- **Severity Level**: Mild, Moderate, Severe, Normal
- **Nutrient Weights**: Custom weights for each nutrient based on disease and severity

## How It Works

### Scoring Algorithm

1. **Nutrient Weights**: Each disease-severity combination has specific nutrient weights
   - **Positive weights**: Nutrients to maximize (beneficial)
   - **Negative weights**: Nutrients to minimize (harmful)

2. **Normalization**: Nutrient values are normalized to 0-1 scale using min-max normalization

3. **Score Calculation**:
   - For negative weights (nutrients to minimize): lower value = higher score
   - For positive weights (nutrients to maximize): higher value = higher score
   - Total score = sum of weighted nutrient scores

### Nutrient Weights

#### Diabetes
| Severity | Calories | Carbs | Sugar | Fiber | Protein | Fat |
|----------|----------|-------|-------|-------|---------|-----|
| Normal   | -0.2     | -0.3  | -0.3  | +0.3  | +0.2    | -0.1|
| Mild     | -0.3     | -0.4  | -0.5  | +0.4  | +0.3    | -0.2|
| Moderate | -0.4     | -0.5  | -0.6  | +0.5  | +0.4    | -0.3|
| Severe   | -0.5     | -0.6  | -0.7  | +0.6  | +0.5    | -0.4|

#### Obesity
| Severity | Calories | Fat | Carbs | Protein | Fiber | Sugar |
|----------|----------|-----|-------|---------|-------|-------|
| Normal   | -0.3     | -0.2| -0.2  | +0.3    | +0.2  | -0.2  |
| Mild     | -0.5     | -0.4| -0.3  | +0.4    | +0.3  | -0.4  |
| Moderate | -0.6     | -0.5| -0.4  | +0.5    | +0.4  | -0.5  |
| Severe   | -0.7     | -0.6| -0.5  | +0.6    | +0.5  | -0.6  |

#### Kidney Disease
| Severity | Sodium | Potassium | Protein | Phosphorus | Calories | Fiber |
|----------|--------|-----------|---------|------------|----------|-------|
| Normal   | -0.3   | -0.2      | -0.1    | -0.2       | -0.1     | +0.2  |
| Mild     | -0.5   | -0.3      | -0.2    | -0.3       | -0.2     | +0.3  |
| Moderate | -0.6   | -0.4      | -0.3    | -0.4       | -0.3     | +0.4  |
| Severe   | -0.7   | -0.5      | -0.4    | -0.5       | -0.4     | +0.5  |

## Usage

### Basic Usage

```python
from recommendation.nutrition_recommender import NutritionRecommender

# Initialize recommender
recommender = NutritionRecommender('datasets/Indian_Food_Nutrition_Processed.csv')

# Get recommendations for diabetes - moderate severity
top_foods = recommender.recommend_foods(
    disease='diabetes',
    severity='moderate',
    top_n=10
)

# Get recommendations for obesity - severe severity
top_foods = recommender.recommend_foods(
    disease='obesity',
    severity='severe',
    top_n=10
)

# Get recommendations for kidney disease - mild severity
top_foods = recommender.recommend_foods(
    disease='kidney',
    severity='mild',
    top_n=10
)
```

### Compare Specific Foods

```python
# Compare specific foods
comparison = recommender.compare_foods(
    food_names=['Rice', 'Dal', 'Vegetable Curry'],
    disease='diabetes',
    severity='moderate'
)
```

### View Nutrient Weights

```python
# Get weights for specific disease and severity
weights = recommender.get_nutrient_weights('diabetes', 'moderate')
print(weights)
```

## Running the Demo

```bash
python recommendation/nutrition_recommender.py
```

The demo will:
1. Load the Indian Food Nutrition dataset
2. Generate recommendations for:
   - Diabetes (Moderate severity)
   - Obesity (Mild severity)
   - Kidney Disease (Severe severity)
3. Display the nutrient weights for reference

## Output Format

The `recommend_foods()` method returns a DataFrame with:
- Original food nutrition data
- `nutrition_score`: Calculated score for the food
- `nutrient_breakdown`: Dictionary of individual nutrient scores

Example output:
```
Top 10 Recommended Foods:

1. Food Name
   Score: 0.8543
   Key Nutrients:
     - calories: 150
     - protein: 8.5
     - fiber: 3.2
     ...
```

## Customization

### Modify Nutrient Weights

Edit the `_define_nutrient_weights()` method in `nutrition_recommender.py`:

```python
weights = {
    'diabetes': {
        'mild': {
            'calories': -0.3,  # Adjust weight
            'fiber': 0.4,      # Adjust weight
            # ... add more nutrients
        },
        # ... other severities
    },
    # ... other diseases
}
```

### Add New Diseases

Add a new disease to the weights dictionary:

```python
weights = {
    # ... existing diseases
    'hypertension': {
        'mild': {
            'sodium': -0.6,
            'potassium': 0.4,
            # ... other nutrients
        },
        # ... other severities
    }
}
```

## Features

- **Multi-Disease Support**: Diabetes, Obesity, Kidney Disease
- **Severity-Based Weights**: Different weights for Mild, Moderate, Severe, Normal
- **Flexible Scoring**: Normalized nutrient values for fair comparison
- **Top-N Recommendations**: Returns specified number of top foods
- **Food Comparison**: Compare specific foods side-by-side
- **Missing Data Handling**: Handles missing nutrient values gracefully

## Important Notes

### Clinical Disclaimer

**This is a machine learning recommendation system for educational purposes. The nutrient weights and recommendations are based on general nutritional guidelines and should NOT be used as medical advice. Always consult qualified healthcare professionals or registered dietitians for personalized nutrition recommendations.**

### Data Requirements

The food nutrition dataset should contain columns for:
- Food name/identifier
- Calories
- Macronutrients (protein, carbohydrates, fat)
- Fiber
- Sugar
- Micronutrients (sodium, potassium, phosphorus for kidney disease)

The system automatically matches nutrient columns by name (case-insensitive).

## Dependencies

- pandas
- numpy

## Future Enhancements

- [ ] Add user-specific dietary restrictions (vegetarian, vegan, allergies)
- [ ] Implement collaborative filtering with user preferences
- [ ] Add meal planning capabilities
- [ ] Integrate with the deep learning models for personalized recommendations
- [ ] Add more disease types (hypertension, heart disease, etc.)
- [ ] Implement explainable AI for recommendation reasoning
