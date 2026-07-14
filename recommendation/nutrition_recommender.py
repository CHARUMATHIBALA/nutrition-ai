import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
import warnings
warnings.filterwarnings('ignore')
from .severity_classifier import SeverityClassifier


class NutritionRecommender:
    """
    Nutrition Scoring Recommendation Engine
    
    Ranks foods based on disease type and severity using nutrient weights.
    """
    
    def __init__(self, food_data_path: str):
        """
        Initialize the recommender with food nutrition data
        
        Parameters:
        -----------
        food_data_path : str
            Path to the food nutrition dataset
        """
        self.food_data = self._load_food_data(food_data_path)
        self.nutrient_weights = self._define_nutrient_weights()
        self.goal_weights = self._define_goal_weights()
        self.severity_classifier = SeverityClassifier()
        
        # Preprocess food data: convert relevant columns to numeric
        self._preprocess_food_data()
        # Precompute column stats (min, max) for each nutrient column
        self._precompute_column_stats()
        # Precompute nutrient column mappings
        self._precompute_nutrient_columns()
        
    def _load_food_data(self, path: str) -> pd.DataFrame:
        """Load food nutrition data from MySQL, falling back to CSV/Excel"""
        try:
            # Try loading from MySQL first
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from database.db import engine
            query = """
            SELECT 
                f.dish_name AS `Dish Name`,
                n.calories AS `Calories (kcal)`,
                n.carbohydrates AS `Carbohydrates (g)`,
                n.protein AS `Protein (g)`,
                n.fats AS `Fats (g)`,
                n.free_sugar AS `Free Sugar (g)`,
                n.fibre AS `Fibre (g)`,
                n.sodium AS `Sodium (mg)`,
                n.calcium AS `Calcium (mg)`,
                n.iron AS `Iron (mg)`,
                n.vitamin_c AS `Vitamin C (mg)`,
                n.folate AS `Folate (µg)`,
                f.energy_density AS `Energy_Density`,
                f.protein_carb_ratio AS `Protein_Carb_Ratio`,
                f.fiber_carb_ratio AS `Fiber_Carb_Ratio`,
                f.nutrient_density_score AS `Nutrient_Density_Score`,
                f.vegan AS `vegan`,
                f.vegetarian AS `vegetarian`,
                f.gluten_free AS `gluten_free`,
                f.diabetic_friendly AS `diabetic_friendly`,
                f.hypertension_friendly AS `hypertension_friendly`,
                f.kidney_friendly AS `kidney_friendly`,
                f.obesity_friendly AS `obesity_friendly`,
                f.heart_disease_friendly AS `heart_disease_friendly`
            FROM food_items f
            JOIN nutrition_facts n ON f.id = n.food_id
            """
            with engine.connect() as conn:
                df = pd.read_sql(query, conn)
                if not df.empty:
                    print("Loaded food nutrition data successfully from MySQL database.")
                    return df
        except Exception as e:
            print(f"Failed to load food from MySQL ({e}), falling back to file: {path}")

        print(f"Loading food nutrition data from file {path}...")
        if path.endswith('.xlsx') or path.endswith('.xls'):
            df = pd.read_excel(path)
        else:
            # Try different encodings
            try:
                df = pd.read_csv(path)
            except UnicodeDecodeError:
                try:
                    df = pd.read_csv(path, encoding='latin1')
                except:
                    df = pd.read_csv(path, encoding='cp1252')
        
        print(f"Loaded {len(df)} food items")
        return df
    
    def _preprocess_food_data(self):
        """Convert numeric columns to numeric type, handle NaNs"""
        name_keywords = ('name', 'dish', 'food', 'item')
        for col in self.food_data.columns:
            if self.food_data[col].dtype != 'object':
                continue
            if any(keyword in col.lower() for keyword in name_keywords):
                continue
            self.food_data[col] = pd.to_numeric(self.food_data[col], errors='coerce')
    
    def _precompute_column_stats(self):
        """Precompute min and max for all numeric columns to avoid repeated calculations"""
        self.column_stats = {}
        for col in self.food_data.columns:
            if pd.api.types.is_numeric_dtype(self.food_data[col]):
                col_data = self.food_data[col].dropna()
                if len(col_data) > 0:
                    self.column_stats[col] = {
                        'min': col_data.min(),
                        'max': col_data.max()
                    }
    
    def _precompute_nutrient_columns(self):
        """Precompute which columns correspond to each nutrient category"""
        self.nutrient_columns = {}
        
        # Protein
        protein_cols = [col for col in self.food_data.columns if 'protein' in col.lower()]
        if protein_cols:
            self.nutrient_columns['protein'] = protein_cols[0]
        
        # Fiber
        fiber_cols = [col for col in self.food_data.columns if 'fiber' in col.lower()]
        if fiber_cols:
            self.nutrient_columns['fiber'] = fiber_cols[0]
        
        # Vitamins
        vitamin_keywords = ['vitamin', 'vit', 'a', 'c', 'd', 'e', 'k', 'b12', 'b6', 'folate', 'niacin', 'riboflavin', 'thiamine']
        self.nutrient_columns['vitamins'] = [
            col for col in self.food_data.columns 
            if any(vit in col.lower() for vit in vitamin_keywords) and 'fat' not in col.lower()
        ]
        
        # Minerals
        mineral_keywords = ['calcium', 'iron', 'magnesium', 'zinc', 'potassium', 'sodium', 'phosphorus', 'copper', 'manganese', 'selenium']
        self.nutrient_columns['minerals'] = [
            col for col in self.food_data.columns 
            if any(mineral in col.lower() for mineral in mineral_keywords) and 'sodium' not in col.lower()
        ]
        
        # Sugar
        sugar_cols = [col for col in self.food_data.columns if 'sugar' in col.lower() and 'free' not in col.lower()]
        if sugar_cols:
            self.nutrient_columns['sugar'] = sugar_cols[0]
        
        # Fat
        fat_cols = [col for col in self.food_data.columns if 'fat' in col.lower() and 'saturated' not in col.lower()]
        if fat_cols:
            self.nutrient_columns['fat'] = fat_cols[0]
        
        # Sodium
        sodium_cols = [col for col in self.food_data.columns if 'sodium' in col.lower()]
        if sodium_cols:
            self.nutrient_columns['sodium'] = sodium_cols[0]
        
        # Other nutrients for weight calculation
        nutrient_map = {
            'calories': 'calories',
            'carbohydrates': 'carbohydrates',
            'sugar': 'sugar',
            'protein': 'protein',
            'fat': 'fats',
            'fiber': 'fiber',
            'sodium': 'sodium',
            'potassium': 'potassium',
            'phosphorus': 'phosphorus',
            'saturated_fat': 'saturated_fat',
            'cholesterol': 'cholesterol',
            'omega_3': 'omega_3'
        }
        
        for nutrient, keyword in nutrient_map.items():
            if nutrient not in self.nutrient_columns:
                cols = [col for col in self.food_data.columns if keyword in col.lower()]
                if cols:
                    self.nutrient_columns[nutrient] = cols[0]
    
    def _define_nutrient_weights(self) -> Dict[str, Dict[str, float]]:
        """
        Define nutrient weights for different disease types and severities.
        
        Positive weights: nutrients to maximize (beneficial)
        Negative weights: nutrients to minimize (harmful)
        
        Returns:
        --------
        dict : Nested dictionary of weights
        """
        weights = {
            'diabetes': {
                'mild': {
                    'calories': -0.3,
                    'carbohydrates': -0.4,
                    'sugar': -0.5,
                    'fiber': 0.4,
                    'protein': 0.3,
                    'fat': -0.2
                },
                'moderate': {
                    'calories': -0.4,
                    'carbohydrates': -0.5,
                    'sugar': -0.6,
                    'fiber': 0.5,
                    'protein': 0.4,
                    'fat': -0.3
                },
                'severe': {
                    'calories': -0.5,
                    'carbohydrates': -0.6,
                    'sugar': -0.7,
                    'fiber': 0.6,
                    'protein': 0.5,
                    'fat': -0.4
                },
                'normal': {
                    'calories': -0.2,
                    'carbohydrates': -0.3,
                    'sugar': -0.3,
                    'fiber': 0.3,
                    'protein': 0.2,
                    'fat': -0.1
                }
            },
            'obesity': {
                'mild': {
                    'calories': -0.5,
                    'fat': -0.4,
                    'carbohydrates': -0.3,
                    'protein': 0.4,
                    'fiber': 0.3,
                    'sugar': -0.4
                },
                'moderate': {
                    'calories': -0.6,
                    'fat': -0.5,
                    'carbohydrates': -0.4,
                    'protein': 0.5,
                    'fiber': 0.4,
                    'sugar': -0.5
                },
                'severe': {
                    'calories': -0.7,
                    'fat': -0.6,
                    'carbohydrates': -0.5,
                    'protein': 0.6,
                    'fiber': 0.5,
                    'sugar': -0.6
                },
                'normal': {
                    'calories': -0.3,
                    'fat': -0.2,
                    'carbohydrates': -0.2,
                    'protein': 0.3,
                    'fiber': 0.2,
                    'sugar': -0.2
                }
            },
            'kidney': {
                'mild': {
                    'sodium': -0.5,
                    'potassium': -0.3,
                    'protein': -0.2,
                    'phosphorus': -0.3,
                    'calories': -0.2,
                    'fiber': 0.3
                },
                'moderate': {
                    'sodium': -0.6,
                    'potassium': -0.4,
                    'protein': -0.3,
                    'phosphorus': -0.4,
                    'calories': -0.3,
                    'fiber': 0.4
                },
                'severe': {
                    'sodium': -0.7,
                    'potassium': -0.5,
                    'protein': -0.4,
                    'phosphorus': -0.5,
                    'calories': -0.4,
                    'fiber': 0.5
                },
                'normal': {
                    'sodium': -0.3,
                    'potassium': -0.2,
                    'protein': -0.1,
                    'phosphorus': -0.2,
                    'calories': -0.1,
                    'fiber': 0.2
                }
            },
            'hypertension': {
                'mild': {
                    'sodium': -0.6,
                    'potassium': 0.4,
                    'calories': -0.3,
                    'fiber': 0.3,
                    'fat': -0.2,
                    'sugar': -0.3
                },
                'moderate': {
                    'sodium': -0.7,
                    'potassium': 0.5,
                    'calories': -0.4,
                    'fiber': 0.4,
                    'fat': -0.3,
                    'sugar': -0.4
                },
                'severe': {
                    'sodium': -0.8,
                    'potassium': 0.6,
                    'calories': -0.5,
                    'fiber': 0.5,
                    'fat': -0.4,
                    'sugar': -0.5
                },
                'normal': {
                    'sodium': -0.3,
                    'potassium': 0.2,
                    'calories': -0.2,
                    'fiber': 0.2,
                    'fat': -0.1,
                    'sugar': -0.2
                }
            },
            'heart_disease': {
                'mild': {
                    'sodium': -0.5,
                    'fat': -0.4,
                    'saturated_fat': -0.5,
                    'cholesterol': -0.4,
                    'fiber': 0.4,
                    'omega_3': 0.5
                },
                'moderate': {
                    'sodium': -0.6,
                    'fat': -0.5,
                    'saturated_fat': -0.6,
                    'cholesterol': -0.5,
                    'fiber': 0.5,
                    'omega_3': 0.6
                },
                'severe': {
                    'sodium': -0.7,
                    'fat': -0.6,
                    'saturated_fat': -0.7,
                    'cholesterol': -0.6,
                    'fiber': 0.6,
                    'omega_3': 0.7
                },
                'normal': {
                    'sodium': -0.3,
                    'fat': -0.2,
                    'saturated_fat': -0.3,
                    'cholesterol': -0.2,
                    'fiber': 0.3,
                    'omega_3': 0.3
                }
            }
        }
        
        return weights
    
    def _define_goal_weights(self) -> Dict[str, Dict[str, float]]:
        """
        Define nutrient weights for different health goals.
        
        These weights are applied on top of disease-specific weights to further
        personalize recommendations based on user's health goals.
        
        Returns:
        --------
        dict : Nested dictionary of goal-specific nutrient weights
        """
        goal_weights = {
            'weight_loss': {
                'calories': -0.6,
                'protein': 0.5,
                'fiber': 0.6,
                'fat': -0.4,
                'sugar': -0.5,
                'carbohydrates': -0.3
            },
            'weight_gain': {
                'calories': 0.6,
                'protein': 0.5,
                'fiber': 0.3,
                'fat': 0.4,
                'carbohydrates': 0.5,
                'sugar': 0.2
            },
            'maintain_weight': {
                'calories': 0.0,
                'protein': 0.3,
                'fiber': 0.4,
                'fat': 0.0,
                'sugar': -0.2,
                'carbohydrates': 0.0
            },
            'muscle_gain': {
                'calories': 0.4,
                'protein': 0.8,
                'fiber': 0.3,
                'fat': 0.3,
                'carbohydrates': 0.5,
                'sugar': 0.1
            },
            'reduce_sugar': {
                'calories': -0.3,
                'protein': 0.3,
                'fiber': 0.5,
                'fat': -0.2,
                'sugar': -0.8,
                'carbohydrates': -0.4
            },
            'reduce_cholesterol': {
                'calories': -0.3,
                'protein': 0.4,
                'fiber': 0.7,
                'fat': -0.6,
                'saturated_fat': -0.8,
                'cholesterol': -0.7,
                'omega_3': 0.6
            },
            'improve_kidney_health': {
                'sodium': -0.7,
                'potassium': -0.4,
                'protein': -0.3,
                'phosphorus': -0.5,
                'fiber': 0.4,
                'calories': -0.2
            }
        }
        
        return goal_weights
    
    def _normalize_nutrient(self, value: float, nutrient_col: str) -> float:
        """
        Normalize nutrient value to 0-1 scale for scoring
        
        Parameters:
        -----------
        value : float
            Nutrient value
        nutrient_col : str
            Column name of the nutrient
        
        Returns:
        --------
        float : Normalized value
        """
        if pd.isna(value):
            return 0.5  # Neutral value for missing data
        
        # Get column statistics
        col_data = self.food_data[nutrient_col].dropna()
        
        if len(col_data) == 0:
            return 0.5
        
        min_val = col_data.min()
        max_val = col_data.max()
        
        if max_val == min_val:
            return 0.5
        
        # Min-max normalization
        normalized = (value - min_val) / (max_val - min_val)
        
        return normalized
    
    def calculate_food_score(self, food_row: pd.Series, disease: str, severity: str, goal: str = None) -> Tuple[float, Dict[str, float], Dict[str, float]]:
        """
        Calculate nutrition score for a food item based on disease, severity, and goal
        
        Parameters:
        -----------
        food_row : pd.Series
            Row containing food nutrition data
        disease : str
            Disease type (diabetes, obesity, kidney, hypertension, heart_disease)
        severity : str
            Severity level (mild, moderate, severe, normal)
        goal : str, optional
            Health goal (weight_loss, weight_gain, maintain_weight, muscle_gain, etc.)
        
        Returns:
        --------
        tuple : (total_score, nutrient_scores, component_scores)
        """
        disease = disease.lower()
        severity = severity.lower()
        
        # Get weights for disease and severity
        if disease not in self.nutrient_weights:
            raise ValueError(f"Unknown disease: {disease}. Available: {list(self.nutrient_weights.keys())}")
        
        if severity not in self.nutrient_weights[disease]:
            raise ValueError(f"Unknown severity: {severity}. Available: {list(self.nutrient_weights[disease].keys())}")
        
        weights = self.nutrient_weights[disease][severity].copy()
        
        # Apply goal-based weights if goal is specified
        if goal and goal in self.goal_weights:
            goal_weights = self.goal_weights[goal]
            # Combine disease and goal weights (goal weights get 30% influence)
            for nutrient, goal_weight in goal_weights.items():
                if nutrient in weights:
                    weights[nutrient] = weights[nutrient] * 0.7 + goal_weight * 0.3
                else:
                    weights[nutrient] = goal_weight * 0.3
        
        nutrient_scores = {}
        total_score = 0
        
        # Calculate component scores
        component_scores = self._calculate_component_scores(food_row)
        
        # Helper to get normalized nutrient value using precomputed stats
        def get_normalized_nutrient(col_name, value):
            if col_name not in self.column_stats:
                return 0.0
            stats = self.column_stats[col_name]
            min_val = stats['min']
            max_val = stats['max']
            try:
                val = float(value) if pd.notna(value) else 0.0
                normalized = (val - min_val) / (max_val - min_val + 0.001)
                return float(normalized) if isinstance(normalized, (int, float)) else 0.0
            except (ValueError, TypeError, ZeroDivisionError):
                return 0.0
        
        # Calculate score for each nutrient based on disease weights
        for nutrient, weight in weights.items():
            # Find matching column in food data
            if nutrient not in self.nutrient_columns:
                continue
            
            nutrient_col = self.nutrient_columns[nutrient]
            nutrient_value = food_row.get(nutrient_col, 0)
            
            # Normalize nutrient value
            normalized_value = get_normalized_nutrient(nutrient_col, nutrient_value)
            
            # Calculate weighted score
            # For negative weights (nutrients to minimize): lower value = higher score
            # For positive weights (nutrients to maximize): higher value = higher score
            if weight < 0:
                # Invert for nutrients to minimize
                nutrient_score = (1 - normalized_value) * abs(weight)
            else:
                nutrient_score = normalized_value * weight
            
            nutrient_scores[nutrient] = nutrient_score
            total_score += nutrient_score
        
        return total_score, nutrient_scores, component_scores
    
    def _calculate_component_scores(self, food_row: pd.Series) -> Dict[str, float]:
        """
        Calculate component scores for nutrition breakdown using precomputed column stats
        
        Parameters:
        -----------
        food_row : pd.Series
            Row containing food nutrition data
        
        Returns:
        --------
        dict : Component scores (protein, fiber, vitamins, minerals, sugar_penalty, fat_penalty, sodium_penalty)
        """
        component_scores = {
            'protein_score': 0.0,
            'fiber_score': 0.0,
            'vitamin_score': 0.0,
            'mineral_score': 0.0,
            'sugar_penalty': 0.0,
            'fat_penalty': 0.0,
            'sodium_penalty': 0.0
        }
        
        def get_normalized_value(col_name, value):
            """Helper function to get normalized value using precomputed stats"""
            if col_name not in self.column_stats:
                return 0.0
            stats = self.column_stats[col_name]
            min_val = stats['min']
            max_val = stats['max']
            try:
                val = float(value) if pd.notna(value) else 0.0
                normalized = (val - min_val) / (max_val - min_val + 0.001)
                return float(normalized) if isinstance(normalized, (int, float)) else 0.0
            except (ValueError, TypeError, ZeroDivisionError):
                return 0.0
        
        # Protein Score
        if 'protein' in self.nutrient_columns:
            col = self.nutrient_columns['protein']
            val = food_row.get(col, 0)
            normalized = get_normalized_value(col, val)
            component_scores['protein_score'] = normalized * 0.25
        
        # Fiber Score
        if 'fiber' in self.nutrient_columns:
            col = self.nutrient_columns['fiber']
            val = food_row.get(col, 0)
            normalized = get_normalized_value(col, val)
            component_scores['fiber_score'] = normalized * 0.25
        
        # Vitamin Score
        if 'vitamins' in self.nutrient_columns and self.nutrient_columns['vitamins']:
            vitamin_scores = []
            for col in self.nutrient_columns['vitamins']:
                val = food_row.get(col, 0)
                normalized = get_normalized_value(col, val)
                if normalized > 0:
                    vitamin_scores.append(normalized)
            if vitamin_scores:
                component_scores['vitamin_score'] = sum(vitamin_scores) / len(self.nutrient_columns['vitamins']) * 0.25
        
        # Mineral Score
        if 'minerals' in self.nutrient_columns and self.nutrient_columns['minerals']:
            mineral_scores = []
            for col in self.nutrient_columns['minerals']:
                val = food_row.get(col, 0)
                normalized = get_normalized_value(col, val)
                if normalized > 0:
                    mineral_scores.append(normalized)
            if mineral_scores:
                component_scores['mineral_score'] = sum(mineral_scores) / len(self.nutrient_columns['minerals']) * 0.25
        
        # Sugar Penalty
        if 'sugar' in self.nutrient_columns:
            col = self.nutrient_columns['sugar']
            val = food_row.get(col, 0)
            normalized = get_normalized_value(col, val)
            component_scores['sugar_penalty'] = normalized * 0.2
        
        # Fat Penalty
        if 'fat' in self.nutrient_columns:
            col = self.nutrient_columns['fat']
            val = food_row.get(col, 0)
            normalized = get_normalized_value(col, val)
            component_scores['fat_penalty'] = normalized * 0.15
        
        # Sodium Penalty
        if 'sodium' in self.nutrient_columns:
            col = self.nutrient_columns['sodium']
            val = food_row.get(col, 0)
            normalized = get_normalized_value(col, val)
            component_scores['sodium_penalty'] = normalized * 0.15
        
        return component_scores
    
    def calculate_nutrition_score(self, component_scores: Dict[str, float]) -> float:
        """
        Calculate overall nutrition score from component scores
        
        Nutrition Score = Protein + Fiber + Vitamin + Mineral - Sugar - Fat - Sodium
        
        Parameters:
        -----------
        component_scores : dict
            Component scores dictionary
        
        Returns:
        --------
        float : Nutrition score (0-1 scale)
        """
        nutrition_score = (
            component_scores['protein_score'] +
            component_scores['fiber_score'] +
            component_scores['vitamin_score'] +
            component_scores['mineral_score'] -
            component_scores['sugar_penalty'] -
            component_scores['fat_penalty'] -
            component_scores['sodium_penalty']
        )
        
        # Normalize to 0-1 scale
        return max(0, min(1, nutrition_score))
    
    def calculate_health_score(self, food_row: pd.Series, disease: str, severity: str) -> float:
        """
        Calculate health score based on disease-specific recommendations
        
        Parameters:
        -----------
        food_row : pd.Series
            Row containing food nutrition data
        disease : str
            Disease type
        severity : str
            Severity level
        
        Returns:
        --------
        float : Health score (0-1 scale)
        """
        disease_score, _, _ = self.calculate_food_score(food_row, disease, severity)
        
        # Normalize disease score to 0-1
        max_possible_score = sum(abs(w) for w in self.nutrient_weights[disease][severity].values())
        health_score = disease_score / max_possible_score if max_possible_score > 0 else 0
        
        return max(0, min(1, health_score))
    
    def calculate_recommendation_score(self, nutrition_score: float, health_score: float, disease: str) -> float:
        """
        Calculate final recommendation score combining nutrition and health scores
        
        Recommendation Score = 0.6 * Health Score + 0.4 * Nutrition Score
        
        Parameters:
        -----------
        nutrition_score : float
            Overall nutrition score (0-1)
        health_score : float
            Disease-specific health score (0-1)
        disease : str
            Disease type for weighting
        
        Returns:
        --------
        float : Recommendation score (0-1 scale)
        """
        # Weight health score higher for disease-specific recommendations
        health_weight = 0.6
        nutrition_weight = 0.4
        
        recommendation_score = (health_weight * health_score) + (nutrition_weight * nutrition_score)
        
        return max(0, min(1, recommendation_score))
    
    def recommend_foods(self, disease: str, severity: str = None, 
                       top_n: int = 10, verbose: bool = False, goal: str = None, **markers) -> tuple:
        """
        Recommend top N foods based on disease, severity, and goal
        
        Parameters:
        -----------
        disease : str
            Disease type (diabetes, obesity, kidney, hypertension, heart_disease)
        severity : str, optional
            Severity level (mild, moderate, severe, normal). If not provided,
            will be auto-calculated from medical markers
        top_n : int
            Number of recommendations to return
        verbose : bool, optional
            Whether to print verbose output
        goal : str, optional
            Health goal (weight_loss, weight_gain, maintain_weight, muscle_gain, etc.)
        **markers : dict
            Medical markers for auto-severity classification
            (e.g., hba1c=7.5 for diabetes, systolic=140, diastolic=90 for hypertension)
        
        Returns:
        --------
        tuple : (pd.DataFrame, str) - Top N recommended foods with scores and the severity that was actually used
        """
        import logging
        logger = logging.getLogger(__name__)
        
        # Validate inputs
        if not disease or disease == 'none':
            disease = 'diabetes'
            logger.warning(f"No disease specified, defaulting to {disease}")
        
        if len(self.food_data) == 0:
            logger.error("Food data is empty! Cannot generate recommendations.")
            raise ValueError("No food data available for recommendations")
        
        if goal:
            logger.info(f"Applying goal-based personalization: {goal}")
        
        # Auto-classify severity if markers provided and severity not specified
        if severity is None and markers:
            try:
                severity = self.severity_classifier.get_severity_from_markers(disease, **markers)
                if verbose:
                    print(f"Auto-classified severity: {severity}")
                logger.info(f"Auto-classified severity: {severity}")
            except ValueError as e:
                if verbose:
                    print(f"Could not auto-classify severity: {e}")
                logger.warning(f"Could not auto-classify severity: {e}")
                severity = 'moderate'  # Default fallback
        elif severity is None:
            severity = 'moderate'  # Default if neither provided
            logger.info("Using default severity: moderate")
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"GENERATING RECOMMENDATIONS")
            print(f"Disease: {disease.upper()}")
            print(f"Severity: {severity.upper()}")
            if goal:
                print(f"Goal: {goal.upper()}")
            if markers:
                print(f"Medical Markers: {markers}")
            print(f"{'='*60}\n")
        
        logger.info(f"Generating recommendations for {len(self.food_data)} foods")
        
        # Calculate scores for all foods
        scores = []
        nutrient_breakdowns = []
        component_breakdowns = []
        nutrition_scores = []
        health_scores = []
        recommendation_scores = []
        
        try:
            for idx, row in self.food_data.iterrows():
                total_score, nutrient_scores, component_scores = self.calculate_food_score(
                    row, disease, severity, goal
                )
                scores.append(total_score)
                nutrient_breakdowns.append(nutrient_scores)
                component_breakdowns.append(component_scores)
                
                # Calculate additional scores
                nutrition_score = self.calculate_nutrition_score(component_scores)
                health_score = self.calculate_health_score(row, disease, severity)
                recommendation_score = self.calculate_recommendation_score(nutrition_score, health_score, disease)
                
                nutrition_scores.append(nutrition_score)
                health_scores.append(health_score)
                recommendation_scores.append(recommendation_score)
        except Exception as e:
            logger.error(f"Error calculating scores: {e}")
            raise
        
        # Add scores to dataframe
        self.food_data['nutrition_score'] = scores
        self.food_data['nutrient_breakdown'] = nutrient_breakdowns
        self.food_data['component_scores'] = component_breakdowns
        self.food_data['overall_nutrition_score'] = nutrition_scores
        self.food_data['health_score'] = health_scores
        self.food_data['recommendation_score'] = recommendation_scores
        
        # Sort by recommendation score (descending)
        ranked_foods = self.food_data.sort_values('recommendation_score', ascending=False)
        
        # Get top N
        top_foods = ranked_foods.head(top_n).copy()
        
        logger.info(f"Top {top_n} foods selected. Score range: {top_foods['recommendation_score'].min():.4f} - {top_foods['recommendation_score'].max():.4f}")
        
        # Fallback: Ensure at least one recommendation is returned
        if len(top_foods) == 0:
            logger.warning("No recommendations generated, using fallback mechanism")
            top_foods = self.food_data.head(min(top_n, len(self.food_data)))
            if len(top_foods) == 0:
                raise ValueError("Cannot generate recommendations - no food data available")
        
        # Display results if verbose is True
        if verbose:
            print(f"Top {top_n} Recommended Foods:\n")
            
            # Try to find food name column
            name_cols = [col for col in top_foods.columns if any(keyword in col.lower() 
                       for keyword in ['name', 'food', 'item', 'dish'])]
            
            display_col = name_cols[0] if name_cols else top_foods.columns[0]
            
            for rank, (idx, row) in enumerate(top_foods.iterrows(), 1):
                print(f"{rank}. {row[display_col]}")
                print(f"   Recommendation Score: {row['recommendation_score']:.4f}")
                print(f"   Health Score: {row['health_score']:.4f}")
                print(f"   Nutrition Score: {row['overall_nutrition_score']:.4f}")
                
                # Show component breakdown
                components = row['component_scores']
                print(f"   Component Scores:")
                print(f"     - Protein: {components['protein_score']:.4f}")
                print(f"     - Fiber: {components['fiber_score']:.4f}")
                print(f"     - Vitamins: {components['vitamin_score']:.4f}")
                print(f"     - Minerals: {components['mineral_score']:.4f}")
                print(f"     - Sugar Penalty: -{components['sugar_penalty']:.4f}")
                print(f"     - Fat Penalty: -{components['fat_penalty']:.4f}")
                print(f"     - Sodium Penalty: -{components['sodium_penalty']:.4f}")
                
                # Show key nutrients
                nutrient_cols = [col for col in row.index 
                               if any(nut in col.lower() for nut in 
                                      ['calories', 'protein', 'carbs', 'fat', 'fiber', 
                                       'sugar', 'sodium', 'potassium'])]
                
                if nutrient_cols:
                    print("   Key Nutrients:")
                    for col in nutrient_cols[:5]:  # Show top 5 nutrients
                        val = row[col]
                        if pd.notna(val):
                            print(f"     - {col}: {val}")
                print()
        
        return top_foods, severity
    
    def get_macro_targets(self, daily_calories: int, goal: str = None) -> Dict[str, float]:
        """
        Calculate macro targets (protein, fat, carbs) based on daily calories and goal
        
        Parameters:
        -----------
        daily_calories : int
            Daily calorie target
        goal : str, optional
            Health goal for macro distribution
        
        Returns:
        --------
        dict : Macro targets in grams and percentages
        """
        # Default macro ratios (protein:fat:carbs)
        default_ratios = {'protein': 0.25, 'fat': 0.30, 'carbs': 0.45}
        
        # Goal-specific macro ratios
        goal_ratios = {
            'weight_loss': {'protein': 0.35, 'fat': 0.25, 'carbs': 0.40},
            'weight_gain': {'protein': 0.25, 'fat': 0.35, 'carbs': 0.40},
            'maintain_weight': {'protein': 0.25, 'fat': 0.30, 'carbs': 0.45},
            'muscle_gain': {'protein': 0.40, 'fat': 0.25, 'carbs': 0.35},
            'reduce_sugar': {'protein': 0.30, 'fat': 0.30, 'carbs': 0.40},
            'reduce_cholesterol': {'protein': 0.30, 'fat': 0.20, 'carbs': 0.50},
            'improve_kidney_health': {'protein': 0.15, 'fat': 0.30, 'carbs': 0.55}
        }
        
        # Use goal-specific ratios if goal is provided, otherwise use default
        ratios = goal_ratios.get(goal, default_ratios) if goal else default_ratios
        
        # Calculate grams (protein: 4 cal/g, fat: 9 cal/g, carbs: 4 cal/g)
        protein_grams = int(daily_calories * ratios['protein'] / 4)
        fat_grams = int(daily_calories * ratios['fat'] / 9)
        carbs_grams = int(daily_calories * ratios['carbs'] / 4)
        
        return {
            'protein': {
                'grams': protein_grams,
                'calories': int(daily_calories * ratios['protein']),
                'percentage': int(ratios['protein'] * 100)
            },
            'fat': {
                'grams': fat_grams,
                'calories': int(daily_calories * ratios['fat']),
                'percentage': int(ratios['fat'] * 100)
            },
            'carbohydrates': {
                'grams': carbs_grams,
                'calories': int(daily_calories * ratios['carbs']),
                'percentage': int(ratios['carbs'] * 100)
            },
            'goal_used': goal or 'default'
        }
    
    def get_nutrient_weights(self, disease: str, severity: str) -> Dict[str, float]:
        """
        Get the nutrient weights for a specific disease and severity
        
        Parameters:
        -----------
        disease : str
            Disease type
        severity : str
            Severity level
        
        Returns:
        --------
        dict : Nutrient weights
        """
        disease = disease.lower()
        severity = severity.lower()
        
        if disease not in self.nutrient_weights:
            raise ValueError(f"Unknown disease: {disease}")
        
        if severity not in self.nutrient_weights[disease]:
            raise ValueError(f"Unknown severity: {severity}")
        
        return self.nutrient_weights[disease][severity]
    
    def get_available_diseases(self) -> List[str]:
        """Get list of available diseases"""
        return list(self.nutrient_weights.keys())
    
    def get_marker_info(self, disease: str) -> Dict:
        """
        Get marker information for a disease
        
        Parameters:
        -----------
        disease : str
            Disease type
            
        Returns:
        --------
        dict : Marker information including ranges and descriptions
        """
        return self.severity_classifier.get_marker_ranges(disease)
    
    def compare_foods(self, food_names: List[str], disease: str, 
                     severity: str) -> pd.DataFrame:
        """
        Compare specific foods for a given disease and severity
        
        Parameters:
        -----------
        food_names : list
            List of food names to compare
        disease : str
            Disease type
        severity : str
            Severity level
        
        Returns:
        --------
        pd.DataFrame : Comparison results
        """
        print(f"\n{'='*60}")
        print(f"FOOD COMPARISON")
        print(f"Disease: {disease.upper()}")
        print(f"Severity: {severity.upper()}")
        print(f"{'='*60}\n")
        
        # Find food name column
        name_cols = [col for col in self.food_data.columns if any(keyword in col.lower() 
                   for keyword in ['name', 'food', 'item', 'dish'])]
        name_col = name_cols[0] if name_cols else self.food_data.columns[0]
        
        # Filter foods
        comparison_foods = self.food_data[self.food_data[name_col].isin(food_names)].copy()
        
        if len(comparison_foods) == 0:
            print("No matching foods found.")
            return pd.DataFrame()
        
        # Calculate scores
        scores = []
        for idx, row in comparison_foods.iterrows():
            total_score, _ = self.calculate_food_score(row, disease, severity)
            scores.append(total_score)
        
        comparison_foods['nutrition_score'] = scores
        comparison_foods = comparison_foods.sort_values('nutrition_score', ascending=False)
        
        print("Comparison Results:\n")
        for idx, row in comparison_foods.iterrows():
            print(f"{row[name_col]}: {row['nutrition_score']:.4f}")
        
        return comparison_foods[[name_col, 'nutrition_score']]


def main():
    """Main function to demonstrate the recommender"""
    
    # Initialize recommender
    food_data_path = 'datasets/Indian_Food_Nutrition_Processed.csv'
    recommender = NutritionRecommender(food_data_path)
    
    print("="*80)
    print("NUTRITION SCORING RECOMMENDATION ENGINE")
    print("="*80)
    
    # Example 1: Diabetes - Moderate severity
    print("\n" + "="*80)
    print("EXAMPLE 1: Diabetes - Moderate Severity")
    print("="*80)
    diabetes_recommendations, _ = recommender.recommend_foods(
        disease='diabetes',
        severity='moderate',
        top_n=10
    )
    
    # Example 2: Obesity - Mild severity
    print("\n" + "="*80)
    print("EXAMPLE 2: Obesity - Mild Severity")
    print("="*80)
    obesity_recommendations, _ = recommender.recommend_foods(
        disease='obesity',
        severity='mild',
        top_n=10
    )
    
    # Example 3: Kidney Disease - Severe severity
    print("\n" + "="*80)
    print("EXAMPLE 3: Kidney Disease - Severe Severity")
    print("="*80)
    kidney_recommendations, _ = recommender.recommend_foods(
        disease='kidney',
        severity='severe',
        top_n=10
    )
    
    # Show nutrient weights for reference
    print("\n" + "="*80)
    print("NUTRIENT WEIGHTS REFERENCE")
    print("="*80)
    
    for disease in ['diabetes', 'obesity', 'kidney']:
        print(f"\n{disease.upper()} Weights:")
        for severity in ['mild', 'moderate', 'severe']:
            weights = recommender.get_nutrient_weights(disease, severity)
            print(f"  {severity.capitalize()}: {weights}")
    
    print("\n" + "="*80)
    print("RECOMMENDATION ENGINE DEMO COMPLETED")
    print("="*80)
    
    return recommender


if __name__ == "__main__":
    recommender = main()
