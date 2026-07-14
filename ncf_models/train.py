import os
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.preprocessing import MinMaxScaler
import pickle

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.model import NCFModel


def generate_training_data(
    n_users: int = 100,
    n_foods: int = 250,
    n_interactions: int = 10000,
    seed: int = 42
):
    """
    Generate synthetic training data for NCF model
    
    Args:
        n_users: Number of synthetic users
        n_foods: Number of synthetic food items
        n_interactions: Number of user-food interactions
        seed: Random seed for reproducibility
        
    Returns:
        Tuple of (ratings_df, user_features_df, food_features_df)
    """
    np.random.seed(seed)
    
    # Generate user IDs and food IDs
    user_ids = [f"user_{i}" for i in range(n_users)]
    food_ids = [f"food_{i}" for i in range(n_foods)]
    
    # Generate user features (age, weight, height, etc.)
    user_features = pd.DataFrame({
        'user_id': user_ids,
        'age': np.random.randint(18, 80, n_users),
        'weight': np.random.randint(40, 150, n_users),
        'height': np.random.randint(140, 200, n_users),
    })
    user_features['bmi'] = user_features['weight'] / ((user_features['height'] / 100) ** 2)
    
    # Generate food features (using existing nutrition data if available)
    food_data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'datasets/Indian_Food_Nutrition_Processed.csv'
    )
    
    food_features = None
    if os.path.exists(food_data_path):
        try:
            # Try different encodings
            try:
                real_foods = pd.read_csv(food_data_path, encoding='utf-8')
            except UnicodeDecodeError:
                try:
                    real_foods = pd.read_csv(food_data_path, encoding='latin1')
                except:
                    real_foods = pd.read_csv(food_data_path, encoding='cp1252')
            
            real_foods = real_foods.head(min(n_foods, len(real_foods))).copy()
            real_foods['food_id'] = [f"food_{i}" for i in range(len(real_foods))]
            
            # Select relevant food features
            feature_cols = [
                'Calories (kcal)', 
                'Protein (g)', 
                'Carbohydrates (g)', 
                'Fats (g)', 
                'Fibre (g)', 
                'Free Sugar (g)'
            ]
            
            food_features = real_foods[['food_id', 'Dish Name'] + feature_cols].copy()
            
            # Update n_foods to match real food count
            n_foods = len(food_features)
            food_ids = food_features['food_id'].tolist()
            
        except Exception as e:
            print(f"WARNING: Could not load real food data: {e}")
    
    # Generate synthetic food features if real data not available
    if food_features is None:
        food_features = pd.DataFrame({
            'food_id': food_ids,
            'calories': np.random.randint(50, 800, n_foods),
            'protein': np.random.uniform(0, 50, n_foods),
            'carbs': np.random.uniform(0, 100, n_foods),
            'fat': np.random.uniform(0, 50, n_foods),
            'fiber': np.random.uniform(0, 20, n_foods),
            'sugar': np.random.uniform(0, 50, n_foods)
        })
    
    # Generate user-food interactions and ratings
    interactions = []
    for _ in range(n_interactions):
        user_idx = np.random.randint(0, n_users)
        food_idx = np.random.randint(0, n_foods)
        
        # Simulate rating (1-5 stars)
        base_rating = np.random.randint(1, 6)
        
        # Add some preference bias based on features
        user_bmi = user_features.iloc[user_idx]['bmi']
        food_calories = food_features.iloc[food_idx].get('calories', 
                                        food_features.iloc[food_idx].get('Calories (kcal)', 0))
        
        # Healthier foods get higher ratings for overweight users
        if user_bmi > 25 and food_calories < 400:
            base_rating += 1
        elif user_bmi < 18.5 and food_calories > 400:
            base_rating += 1
        
        # Clamp rating to 1-5
        rating = np.clip(base_rating, 1, 5)
        
        interactions.append({
            'user_id': user_ids[user_idx],
            'food_id': food_ids[food_idx],
            'rating': rating
        })
    
    ratings_df = pd.DataFrame(interactions)
    return ratings_df, user_features, food_features


def prepare_training_data(
    ratings_df: pd.DataFrame,
    user_features_df: pd.DataFrame,
    food_features_df: pd.DataFrame,
    test_size: float = 0.2
):
    """
    Prepare data for model training
    
    Args:
        ratings_df: User-food rating DataFrame
        user_features_df: User features DataFrame
        food_features_df: Food features DataFrame
        test_size: Proportion of data for testing
        
    Returns:
        Training and testing data, encoders, scalers
    """
    # Encode user and food IDs
    user_encoder = LabelEncoder()
    food_encoder = LabelEncoder()
    
    ratings_df['user_idx'] = user_encoder.fit_transform(ratings_df['user_id'])
    ratings_df['food_idx'] = food_encoder.fit_transform(ratings_df['food_id'])
    
    # Normalize ratings to 0-1
    scaler = MinMaxScaler()
    ratings_df['rating_normalized'] = scaler.fit_transform(
        ratings_df[['rating']]
    ).flatten()
    
    # Split into train and test
    train_df, test_df = train_test_split(
        ratings_df,
        test_size=test_size,
        random_state=42
    )
    
    # Process user features
    user_feature_cols = [col for col in user_features_df.columns 
                        if col not in ['user_id']]
    
    user_feature_scaler = None
    if user_feature_cols:
        user_feature_scaler = MinMaxScaler()
        user_features_scaled = user_feature_scaler.fit_transform(
            user_features_df[user_feature_cols]
        )
        user_features_df = user_features_df.copy()
        for i, col in enumerate(user_feature_cols):
            user_features_df[f'{col}_scaled'] = user_features_scaled[:, i]
    
    # Process food features
    food_feature_cols = [col for col in food_features_df.columns 
                        if col not in ['food_id', 'Dish Name']]
    
    food_feature_scaler = None
    if food_feature_cols:
        food_feature_scaler = MinMaxScaler()
        food_features_scaled = food_feature_scaler.fit_transform(
            food_features_df[food_feature_cols].fillna(0)
        )
        food_features_df = food_features_df.copy()
        for i, col in enumerate(food_feature_cols):
            food_features_df[f'{col}_scaled'] = food_features_scaled[:, i]
    
    # Merge features into train/test dataframes
    train_df = train_df.merge(
        user_features_df, 
        on='user_id', 
        how='left'
    )
    train_df = train_df.merge(
        food_features_df, 
        on='food_id', 
        how='left'
    )
    
    test_df = test_df.merge(
        user_features_df, 
        on='user_id', 
        how='left'
    )
    test_df = test_df.merge(
        food_features_df, 
        on='food_id', 
        how='left'
    )
    
    return (
        train_df, test_df, 
        user_encoder, food_encoder,
        scaler, user_feature_scaler, food_feature_scaler,
        user_feature_cols, food_feature_cols
    )


def train_ncf_model(
    epochs: int = 50,
    batch_size: int = 64,
    model_save_path: str = 'ncf_model.keras',
    metadata_save_path: str = 'ncf_metadata.pkl'
):
    """
    Full training process for NCF model
    
    Args:
        epochs: Number of training epochs
        batch_size: Batch size for training
        model_save_path: Path to save trained model
        metadata_save_path: Path to save training metadata
        
    Training Process Explained:
        1. Generate/load training data (user ratings, user/food features)
        2. Preprocess data (encode IDs, normalize features/ratings)
        3. Split data into training and testing sets
        4. Build NCF model
        5. Train model on training set, validate on test set
        6. Save trained model and metadata
    """
    print("=" * 80)
    print("NEURAL COLLABORATIVE FILTERING - TRAINING PROCESS")
    print("=" * 80)
    
    # Step 1: Generate training data
    print("\nStep 1: Generating training data...")
    ratings_df, user_features_df, food_features_df = generate_training_data()
    print(f"Generated {len(ratings_df)} user-food interactions")
    print(f"{len(user_features_df)} users")
    print(f"{len(food_features_df)} food items")
    
    # Step 2: Prepare training data
    print("\nStep 2: Preprocessing data...")
    (
        train_df, test_df,
        user_encoder, food_encoder,
        rating_scaler, user_feature_scaler, food_feature_scaler,
        user_feature_cols, food_feature_cols
    ) = prepare_training_data(ratings_df, user_features_df, food_features_df)
    print("Data preprocessed successfully")
    
    # Prepare model inputs
    num_users = len(user_encoder.classes_)
    num_foods = len(food_encoder.classes_)
    user_feature_dim = len(user_feature_cols) if user_feature_cols else 0
    food_feature_dim = len(food_feature_cols) if food_feature_cols else 0
    
    print(f"  Number of users: {num_users}")
    print(f"  Number of foods: {num_foods}")
    print(f"  User features: {user_feature_dim}")
    print(f"  Food features: {food_feature_dim}")
    
    # Prepare input arrays
    train_inputs = [
        train_df['user_idx'].values,
        train_df['food_idx'].values
    ]
    test_inputs = [
        test_df['user_idx'].values,
        test_df['food_idx'].values
    ]
    
    if user_feature_dim > 0:
        scaled_user_cols = [f'{col}_scaled' for col in user_feature_cols]
        train_inputs.append(train_df[scaled_user_cols].values)
        test_inputs.append(test_df[scaled_user_cols].values)
    
    if food_feature_dim > 0:
        scaled_food_cols = [f'{col}_scaled' for col in food_feature_cols]
        train_inputs.append(train_df[scaled_food_cols].values)
        test_inputs.append(test_df[scaled_food_cols].values)
    
    # Training labels
    train_labels = train_df['rating_normalized'].values
    test_labels = test_df['rating_normalized'].values
    
    # Step 3: Build model
    print("\nStep 3: Building NCF model...")
    ncf = NCFModel(
        num_users=num_users,
        num_foods=num_foods,
        user_feature_dim=user_feature_dim,
        food_feature_dim=food_feature_dim,
        embedding_dim=32,
        hidden_layers=[64, 32, 16],
        dropout_rate=0.2
    )
    model = ncf.build_model()
    ncf.summary()
    
    # Step 4: Train model
    print("\nStep 4: Training model...")
    history = model.fit(
        train_inputs,
        train_labels,
        epochs=epochs,
        batch_size=batch_size,
        validation_data=(test_inputs, test_labels),
        verbose=1
    )
    
    # Step 5: Save model and metadata
    print("\nStep 5: Saving model...")
    save_dir = os.path.dirname(model_save_path)
    if save_dir and not os.path.exists(save_dir):
        os.makedirs(save_dir, exist_ok=True)
    
    ncf.save_model(model_save_path)
    
    # Save metadata
    metadata = {
        'user_encoder': user_encoder,
        'food_encoder': food_encoder,
        'rating_scaler': rating_scaler,
        'user_feature_scaler': user_feature_scaler,
        'food_feature_scaler': food_feature_scaler,
        'user_feature_cols': user_feature_cols,
        'food_feature_cols': food_feature_cols,
        'user_features_df': user_features_df,
        'food_features_df': food_features_df
    }
    
    with open(metadata_save_path, 'wb') as f:
        pickle.dump(metadata, f)
    print(f"Metadata saved to {metadata_save_path}")
    
    print("\n" + "=" * 80)
    print("TRAINING COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    
    return model, metadata


if __name__ == "__main__":
    # Save model and metadata in models directory
    save_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(save_dir, 'ncf_model.keras')
    metadata_path = os.path.join(save_dir, 'ncf_metadata.pkl')
    
    train_ncf_model(
        epochs=30,
        batch_size=32,
        model_save_path=model_path,
        metadata_save_path=metadata_path
    )
