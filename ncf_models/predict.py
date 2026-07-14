import os
import pickle
import pandas as pd
import numpy as np
import tensorflow as tf


class NCFTrainer:
    def __init__(self, model_path: str, metadata_path: str):
        """
        Load trained NCF model and metadata
        
        Args:
            model_path: Path to trained Keras model
            metadata_path: Path to pickle metadata file
        """
        self.model = tf.keras.models.load_model(model_path)
        with open(metadata_path, 'rb') as f:
            self.metadata = pickle.load(f)
        
        self.user_encoder = self.metadata['user_encoder']
        self.food_encoder = self.metadata['food_encoder']
        self.rating_scaler = self.metadata['rating_scaler']
        self.user_feature_scaler = self.metadata.get('user_feature_scaler')
        self.food_feature_scaler = self.metadata.get('food_feature_scaler')
        self.user_feature_cols = self.metadata.get('user_feature_cols', [])
        self.food_feature_cols = self.metadata.get('food_feature_cols', [])
        self.user_features_df = self.metadata.get('user_features_df')
        self.food_features_df = self.metadata.get('food_features_df')
        
        print("NCF Model loaded successfully!")
    
    def predict_rating(
        self,
        user_id: str,
        food_id: str,
        user_features: dict = None,
        food_features: dict = None
    ) -> float:
        """
        Predict rating for single user-food pair
        
        Args:
            user_id: User ID string
            food_id: Food ID string
            user_features: Optional dict of user features
            food_features: Optional dict of food features
            
        Returns:
            Predicted normalized score (0-1)
        """
        # Encode user and food IDs
        try:
            user_idx = self.user_encoder.transform([user_id])[0]
        except ValueError:
            user_idx = np.random.randint(0, len(self.user_encoder.classes_))
        
        try:
            food_idx = self.food_encoder.transform([food_id])[0]
        except ValueError:
            food_idx = np.random.randint(0, len(self.food_encoder.classes_))
        
        # Prepare inputs
        inputs = [np.array([user_idx]), np.array([food_idx])]
        
        # Add user features if available
        if self.user_feature_cols and user_features:
            user_feat_values = []
            for col in self.user_feature_cols:
                user_feat_values.append(user_features.get(col, 0.0))
            
            user_feat_array = np.array([user_feat_values])
            if self.user_feature_scaler:
                user_feat_array = self.user_feature_scaler.transform(user_feat_array)
            
            inputs.append(user_feat_array)
        elif self.user_feature_cols and self.user_features_df is not None:
            user_row = self.user_features_df[
                self.user_features_df['user_id'] == user_id
            ]
            if len(user_row) > 0:
                user_feat_values = user_row[self.user_feature_cols].values
                if self.user_feature_scaler:
                    user_feat_values = self.user_feature_scaler.transform(user_feat_values)
                
                inputs.append(user_feat_values)
            else:
                inputs.append(np.zeros((1, len(self.user_feature_cols))))
        
        # Add food features if available
        if self.food_feature_cols and food_features:
            food_feat_values = []
            for col in self.food_feature_cols:
                food_feat_values.append(food_features.get(col, 0.0))
            
            food_feat_array = np.array([food_feat_values])
            if self.food_feature_scaler:
                food_feat_array = self.food_feature_scaler.transform(food_feat_array)
            
            inputs.append(food_feat_array)
        elif self.food_feature_cols and self.food_features_df is not None:
            food_row = self.food_features_df[
                self.food_features_df['food_id'] == food_id
            ]
            if len(food_row) > 0:
                food_feat_values = food_row[self.food_feature_cols].values
                if self.food_feature_scaler:
                    food_feat_values = self.food_feature_scaler.transform(food_feat_values)
                
                inputs.append(food_feat_values)
            else:
                inputs.append(np.zeros((1, len(self.food_feature_cols))))
        
        # Predict
        prediction = self.model.predict(inputs, verbose=0)[0][0]
        return float(prediction)
    
    def is_known_user(self, user_id) -> bool:
        """Return True when user_id was seen during NCF training."""
        try:
            self.user_encoder.transform([str(user_id)])
            return True
        except ValueError:
            return False

    def recommend_top_k(
        self,
        user_id: str,
        food_ids: list = None,
        k: int = 10,
        user_features: dict = None,
        food_features_dict: dict = None
    ) -> list:
        """
        Recommend top K foods for user
        
        Args:
            user_id: User ID string
            food_ids: Optional list of food IDs to rank
            k: Number of recommendations to return
            user_features: Optional user features
            food_features_dict: Optional dict mapping food ID to features
            
        Returns:
            List of (food_id, score) tuples sorted by score descending
        """
        if not food_ids:
            food_ids = self.food_encoder.classes_

        if not self.is_known_user(user_id):
            return []
        
        # Predict scores for all foods
        predictions = []
        for food_id in food_ids:
            food_features = food_features_dict.get(food_id) if food_features_dict else None
            score = self.predict_rating(
                user_id, food_id, user_features, food_features
            )
            predictions.append((food_id, score))
        
        # Sort and return top K
        predictions.sort(key=lambda x: x[1], reverse=True)
        return predictions[:k]


def main():
    """Example usage"""
    print("=" * 80)
    print("NCF PREDICTOR - EXAMPLE")
    print("=" * 80)
    
    # Paths
    model_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        'ncf_model.keras'
    )
    metadata_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        'ncf_metadata.pkl'
    )
    
    if not os.path.exists(model_path) or not os.path.exists(metadata_path):
        print("WARNING: Model or metadata not found!")
        print("Please run train.py first.")
        return
    
    # Load model
    predictor = NCFTrainer(model_path, metadata_path)
    
    # Example: Recommend for user_0
    user_id = 'user_0'
    print(f"\nRecommending for {user_id}:")
    recommendations = predictor.recommend_top_k(user_id, k=5)
    
    for i, (food_id, score) in enumerate(recommendations, 1):
        print(f"{i}. {food_id}: Score {score:.4f}")


if __name__ == "__main__":
    main()
