import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
import os
import json
import sys
from typing import List, Dict, Tuple, Optional
from .nutrition_recommender import NutritionRecommender
from .severity_classifier import SeverityClassifier

# Add parent directory to path for importing models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ncf_models.predict import NCFTrainer


class HybridRecommendationSystem:
    def __init__(self, food_data_path: str):
        """
        Initialize Hybrid Recommendation System
        
        Args:
            food_data_path: Path to processed Indian Food Nutrition CSV
        """
        # Load nutrition data
        self.food_data = self._load_food_data(food_data_path)
        self.food_names = self.food_data['Dish Name'].tolist()
        
        # Initialize rule-based system
        self.rule_based = NutritionRecommender(food_data_path)
        self.severity_classifier = SeverityClassifier()
        
        # Preprocess food features for content-based filtering
        self.nutrition_features = self._preprocess_nutrition_features()
        
        # Compute cosine similarity matrix for content-based
        self.food_similarity_matrix = self._compute_content_similarity()
        
        # Load NCF model
        self.ncf = None
        self.food_name_to_id = {}
        self.food_id_to_name = {}
        self._load_ncf_model()
    
    def _load_food_data(self, path: str) -> pd.DataFrame:
        """Load food nutrition data from MySQL, falling back to CSV"""
        try:
            # Try loading from MySQL first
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
            print(f"Failed to load food from MySQL ({e}), falling back to CSV: {path}")

        try:
            return pd.read_csv(path)
        except UnicodeDecodeError:
            try:
                return pd.read_csv(path, encoding='latin1')
            except:
                return pd.read_csv(path, encoding='cp1252')
    
    def _preprocess_nutrition_features(self) -> pd.DataFrame:
        """
        Preprocess nutrition features for content-based filtering
        
        Select and normalize relevant nutrition columns
        """
        # Select relevant numeric columns
        feature_cols = [
            'Calories (kcal)', 
            'Carbohydrates (g)', 
            'Protein (g)', 
            'Fats (g)', 
            'Free Sugar (g)', 
            'Fibre (g)', 
            'Sodium (mg)', 
            'Calcium (mg)', 
            'Iron (mg)', 
            'Vitamin C (mg)', 
            'Folate (µg)'
        ]
        
        # Handle missing values with 0
        features = self.food_data[feature_cols].fillna(0).copy()
        
        # Normalize features using MinMaxScaler (0-1)
        scaler = MinMaxScaler()
        normalized_features = scaler.fit_transform(features)
        
        return pd.DataFrame(
            normalized_features, 
            columns=feature_cols,
            index=self.food_data.index
        )
    
    def _compute_content_similarity(self) -> np.ndarray:
        """
        Compute content-based cosine similarity matrix between foods
        
        Returns:
            (n_foods x n_foods) similarity matrix
        """
        return cosine_similarity(self.nutrition_features)
    
    def _load_ncf_model(self):
        """Load trained NCF model and create food name to ID mapping"""
        model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 'models', 'ncf_model.keras')
        metadata_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                    'models', 'ncf_metadata.pkl')
        
        if os.path.exists(model_path) and os.path.exists(metadata_path):
            self.ncf = NCFTrainer(model_path, metadata_path)
            
            # Create dish name to food ID and vice versa mappings
            food_features_df = self.ncf.food_features_df
            for _, row in food_features_df.iterrows():
                self.food_name_to_id[row['Dish Name']] = row['food_id']
                self.food_id_to_name[row['food_id']] = row['Dish Name']
        else:
            print("NCF model files not found, skipping NCF component")
    
    def _get_content_based_scores(self, liked_foods: Optional[List[str]] = None) -> np.ndarray:
        """
        Get content-based recommendation scores
        
        Args:
            liked_foods: Optional list of food names the user likes
            
        Returns:
            Content-based scores for all foods
        """
        if not liked_foods:
            # If no liked foods, return neutral scores
            return np.zeros(len(self.food_names))
        
        # Get indices of liked foods
        liked_indices = []
        for food in liked_foods:
            if food in self.food_names:
                liked_indices.append(self.food_names.index(food))
        
        if not liked_indices:
            return np.zeros(len(self.food_names))
        
        # Average similarity to liked foods
        content_scores = np.mean(
            self.food_similarity_matrix[:, liked_indices],
            axis=1
        )
        
        return content_scores
    
    def _is_known_ncf_user(self, user_id) -> bool:
        """Return True only when user_id exists in the trained NCF encoder."""
        if self.ncf is None or user_id is None:
            return False
        try:
            self.ncf.user_encoder.transform([str(user_id)])
            return True
        except ValueError:
            return False

    def _get_collaborative_scores(
        self, 
        user_id: Optional[str] = None, 
        liked_foods: Optional[List[str]] = None
    ) -> np.ndarray:
        """
        Get Neural Collaborative Filtering recommendation scores
        
        Args:
            user_id: Optional user ID for personalized NCF
            liked_foods: Optional list of liked foods
            
        Returns:
            NCF scores for all foods
        """
        ncf_scores = np.zeros(len(self.food_names))
        
        if self.ncf is None:
            return ncf_scores

        # Flask session user IDs (ints like 3) are not NCF training IDs (strings like "user_0").
        # Skip the per-food TensorFlow predict loop for unknown users — it can take 30s+ and
        # previously fell back to random indices anyway, producing meaningless scores.
        effective_user_id = str(user_id) if user_id is not None else "user_0"
        if not self._is_known_ncf_user(effective_user_id):
            import logging
            logging.getLogger(__name__).info(
                "Skipping NCF scoring for unknown user_id=%r (would score %d foods individually)",
                user_id,
                len(self.ncf.food_encoder.classes_),
            )
            return ncf_scores
        
        # Get all food IDs from NCF
        all_food_ids = list(self.ncf.food_encoder.classes_)
        
        # Get predictions for all foods
        predictions = self.ncf.recommend_top_k(
            effective_user_id, 
            food_ids=all_food_ids, 
            k=len(all_food_ids)
        )
        
        # Map predictions back to our food names indices
        for food_id, score in predictions:
            if food_id in self.food_id_to_name:
                food_name = self.food_id_to_name[food_id]
                if food_name in self.food_names:
                    idx = self.food_names.index(food_name)
                    ncf_scores[idx] = score
        
        return ncf_scores
    
    def recommend(
        self, 
        disease: str, 
        severity: Optional[str] = None, 
        top_n: int = 10, 
        liked_foods: Optional[List[str]] = None,
        user_id: Optional[str] = None,
        rule_weight: float = 0.5,
        content_weight: float = 0.3,
        collab_weight: float = 0.2,
        goal: Optional[str] = None,
        **markers
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Generate hybrid recommendations
        
        Workflow:
            1. Rule-Based Filtering: Compute disease/severity-specific health scores
            2. Content-Based Filtering: Compute similarity to liked foods using nutrition features
            3. Collaborative Filtering: Compute scores from user/item similarity
            4. Weighted Fusion: Combine all three scores
            5. Re-rank: Return top N foods
        
        Args:
            disease: Disease type (diabetes, obesity, kidney, hypertension, heart_disease)
            severity: Optional severity level (auto-classified if None)
            top_n: Number of recommendations to return
            liked_foods: Optional list of foods the user likes
            user_id: Optional user ID for personalized collaborative filtering
            rule_weight: Weight for rule-based score (default 0.5)
            content_weight: Weight for content-based score (default 0.3)
            collab_weight: Weight for collaborative filtering score (default 0.2)
            goal: Optional health goal for personalization
            **markers: Medical markers for auto severity classification (hba1c, etc.)
            
        Returns:
            Tuple of:
                - DataFrame with top N foods and all scores
                - Dictionary with metadata about the recommendation
        """
        import logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        
        # Validate inputs
        if not disease or disease == 'none':
            disease = 'diabetes'  # Default fallback
            logger.warning(f"No disease specified, defaulting to {disease}")
        
        if len(self.food_data) == 0:
            logger.error("Food data is empty! Cannot generate recommendations.")
            raise ValueError("No food data available for recommendations")
        
        if goal:
            logger.info(f"Applying goal-based personalization: {goal}")
        
        logger.info(f"Generating recommendations for disease={disease}, severity={severity}, top_n={top_n}, goal={goal}")
        
        # Step 1: Get rule-based scores
        try:
            rule_based_df, used_severity = self.rule_based.recommend_foods(
                disease=disease,
                severity=severity,
                top_n=len(self.food_data),  # Get all foods first
                goal=goal,
                **markers
            )
            logger.info(f"Rule-based filtering returned {len(rule_based_df)} foods")
        except Exception as e:
            logger.error(f"Rule-based filtering failed: {e}")
            raise
        
        rule_scores = rule_based_df['recommendation_score'].values
        logger.info(f"Rule scores - min: {rule_scores.min():.4f}, max: {rule_scores.max():.4f}, mean: {rule_scores.mean():.4f}")
        
        # Step 2: Get content-based scores
        content_scores = self._get_content_based_scores(liked_foods)
        logger.info(f"Content-based scores - min: {content_scores.min():.4f}, max: {content_scores.max():.4f}, mean: {content_scores.mean():.4f}")
        
        # Step 3: Get collaborative filtering scores
        collab_scores = self._get_collaborative_scores(user_id, liked_foods)
        logger.info(f"Collaborative scores - min: {collab_scores.min():.4f}, max: {collab_scores.max():.4f}, mean: {collab_scores.mean():.4f}")
        
        # Step 4: Normalize all scores to 0-1 for fair comparison
        def normalize(scores: np.ndarray) -> np.ndarray:
            min_val = np.min(scores)
            max_val = np.max(scores)
            if max_val == min_val:
                return np.full_like(scores, 0.5)
            return (scores - min_val) / (max_val - min_val)
        
        rule_scores_norm = normalize(rule_scores)
        content_scores_norm = normalize(content_scores)
        collab_scores_norm = normalize(collab_scores)
        
        logger.info(f"Normalized scores - Rule: min={rule_scores_norm.min():.4f}, max={rule_scores_norm.max():.4f}")
        logger.info(f"Normalized scores - Content: min={content_scores_norm.min():.4f}, max={content_scores_norm.max():.4f}")
        logger.info(f"Normalized scores - Collab: min={collab_scores_norm.min():.4f}, max={collab_scores_norm.max():.4f}")
        
        # Step 5: Weighted fusion of scores
        total_weight = rule_weight + content_weight + collab_weight
        hybrid_scores = (
            (rule_weight * rule_scores_norm) + 
            (content_weight * content_scores_norm) + 
            (collab_weight * collab_scores_norm)
        ) / total_weight
        
        logger.info(f"Hybrid scores - min: {hybrid_scores.min():.4f}, max: {hybrid_scores.max():.4f}, mean: {hybrid_scores.mean():.4f}")
        logger.info(f"Score weights - Rule: {rule_weight}, Content: {content_weight}, Collab: {collab_weight}")
        
        # Step 6: Combine all scores into a DataFrame
        results = rule_based_df.copy()
        results['content_score'] = content_scores_norm
        results['collab_score'] = collab_scores_norm
        results['hybrid_score'] = hybrid_scores
        
        # Step 7: Sort by hybrid score (descending)
        results = results.sort_values('hybrid_score', ascending=False)
        
        # Step 8: Return top N foods
        top_results = results.head(top_n)
        
        # Fallback: Ensure at least one recommendation is returned
        if len(top_results) == 0:
            logger.warning("No recommendations generated, using fallback mechanism")
            # Return top foods by rule-based score
            top_results = rule_based_df.head(top_n)
            if len(top_results) == 0:
                logger.error("Even fallback failed - no food data available")
                # Last resort: return any food from dataset
                top_results = self.food_data.head(min(top_n, len(self.food_data)))
                if len(top_results) == 0:
                    raise ValueError("Cannot generate recommendations - no food data available")
        
        logger.info(f"Returning {len(top_results)} recommendations")
        
        # Prepare metadata
        metadata = {
            'disease': disease,
            'severity': used_severity,
            'top_n': top_n,
            'weights': {
                'rule_based': rule_weight,
                'content_based': content_weight,
                'collaborative': collab_weight
            },
            'liked_foods_used': liked_foods if liked_foods else [],
            'user_id_used': user_id,
            'total_foods_analyzed': len(self.food_data),
            'fallback_used': len(top_results) < top_n
        }
        
        return top_results, metadata
    
    def get_similar_foods(self, food_name: str, top_n: int = 10) -> pd.DataFrame:
        """
        Get top N similar foods to given food using content-based similarity
        
        Args:
            food_name: Name of the food to find similarities for
            top_n: Number of similar foods to return
            
        Returns:
            DataFrame with top N similar foods
        """
        if food_name not in self.food_names:
            raise ValueError(f"Food '{food_name}' not found in the dataset")
        
        food_idx = self.food_names.index(food_name)
        
        # Get similarity scores
        similarity_scores = self.food_similarity_matrix[food_idx]
        
        # Create results DataFrame
        results = self.food_data.copy()
        results['similarity_score'] = similarity_scores
        
        # Sort by similarity (excluding the food itself)
        results = results.sort_values('similarity_score', ascending=False)
        results = results.iloc[1:]  # Remove the input food
        
        return results.head(top_n)


def main():
    """Example usage of the hybrid recommendation system"""
    print("=" * 80)
    print("HYBRID RECOMMENDATION SYSTEM - EXAMPLE USAGE")
    print("=" * 80)
    
    # Path to food data
    food_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'datasets/cleaned_dataset.csv'
    )
    
    # Initialize system
    hybrid_system = HybridRecommendationSystem(food_path)
    
    # Example 1: Hybrid recommendations for diabetes with HbA1c
    print("\n" + "=" * 80)
    print("EXAMPLE 1: HYBRID RECOMMENDATIONS FOR DIABETES (HbA1c = 8.2)")
    print("=" * 80)
    
    recommendations, metadata = hybrid_system.recommend(
        disease='diabetes',
        hba1c=8.2,
        top_n=5,
        liked_foods=['Lemon chicken', 'Baked stuffed fish'],
        rule_weight=0.5,
        content_weight=0.3,
        collab_weight=0.2
    )
    
    print(f"\nRecommendation Metadata: {json.dumps(metadata, indent=2)}")
    
    print("\nTop Recommendations:")
    for idx, row in recommendations[['Dish Name', 'hybrid_score', 'recommendation_score', 'content_score', 'collab_score']].head(5).iterrows():
        print(f"\n{row['Dish Name']}")
        print(f"  Hybrid Score: {row['hybrid_score']:.4f}")
        print(f"  Rule-Based Score: {row['recommendation_score']:.4f}")
        print(f"  Content-Based Score: {row['content_score']:.4f}")
        print(f"  Collaborative Score: {row['collab_score']:.4f}")
    
    # Example 2: Find similar foods
    print("\n" + "=" * 80)
    print("EXAMPLE 2: SIMILAR FOODS TO 'Lemon Chicken'")
    print("=" * 80)
    
    similar_foods = hybrid_system.get_similar_foods('Lemon chicken', top_n=5)
    
    print("\nTop Similar Foods:")
    for idx, row in similar_foods.iterrows():
        print(f"  {row['Dish Name']} - Similarity: {row['similarity_score']:.4f}")
    
    print("\n" + "=" * 80)
    print("EXAMPLE COMPLETED")
    print("=" * 80)


if __name__ == "__main__":
    main()
