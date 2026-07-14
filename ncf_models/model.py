import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Embedding, Dense, Flatten, Concatenate, Dropout
from tensorflow.keras.optimizers import Adam


class NCFModel:
    def __init__(
        self,
        num_users: int,
        num_foods: int,
        user_feature_dim: int = 0,  # Number of extra user features
        food_feature_dim: int = 0,  # Number of extra food features
        embedding_dim: int = 32,
        hidden_layers: list = [64, 32, 16],
        dropout_rate: float = 0.2,
        learning_rate: float = 0.001
    ):
        """
        Neural Collaborative Filtering Model (with optional content features)
        
        Args:
            num_users: Number of unique users
            num_foods: Number of unique food items
            user_feature_dim: Number of additional user features (optional)
            food_feature_dim: Number of additional food features (optional)
            embedding_dim: Dimension of user and food embeddings
            hidden_layers: List of units for hidden dense layers
            dropout_rate: Dropout rate for regularization
            learning_rate: Learning rate for Adam optimizer
        """
        self.num_users = num_users
        self.num_foods = num_foods
        self.user_feature_dim = user_feature_dim
        self.food_feature_dim = food_feature_dim
        self.embedding_dim = embedding_dim
        self.hidden_layers = hidden_layers
        self.dropout_rate = dropout_rate
        self.learning_rate = learning_rate
        self.model = None

    def build_model(self):
        """Build the NCF model architecture"""
        # Input layers
        user_id_input = Input(shape=(1,), name="user_id_input")
        food_id_input = Input(shape=(1,), name="food_id_input")
        
        # Inputs for optional extra features
        user_features_input = None
        if self.user_feature_dim > 0:
            user_features_input = Input(shape=(self.user_feature_dim,), name="user_features_input")
            
        food_features_input = None
        if self.food_feature_dim > 0:
            food_features_input = Input(shape=(self.food_feature_dim,), name="food_features_input")

        # Embedding layers for user and food IDs
        user_embedding = Embedding(
            input_dim=self.num_users,
            output_dim=self.embedding_dim,
            name="user_embedding",
            embeddings_initializer="he_normal"
        )(user_id_input)
        user_embedding = Flatten()(user_embedding)

        food_embedding = Embedding(
            input_dim=self.num_foods,
            output_dim=self.embedding_dim,
            name="food_embedding",
            embeddings_initializer="he_normal"
        )(food_id_input)
        food_embedding = Flatten()(food_embedding)

        # Concatenate all inputs
        concatenate_inputs = [user_embedding, food_embedding]
        
        if user_features_input is not None:
            concatenate_inputs.append(user_features_input)
        if food_features_input is not None:
            concatenate_inputs.append(food_features_input)
        
        x = Concatenate()(concatenate_inputs)

        # Dense layers
        for units in self.hidden_layers:
            x = Dense(units, activation='relu', kernel_initializer='he_normal')(x)
            if self.dropout_rate > 0:
                x = Dropout(self.dropout_rate)(x)

        # Output layer (predicts rating/score between 0 and 1)
        output = Dense(1, activation='sigmoid', name='prediction')(x)

        # Build and compile model
        model_inputs = [user_id_input, food_id_input]
        if user_features_input is not None:
            model_inputs.append(user_features_input)
        if food_features_input is not None:
            model_inputs.append(food_features_input)
        
        self.model = Model(inputs=model_inputs, outputs=output)
        self.model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='mean_squared_error',
            metrics=['mae']
        )
        
        return self.model

    def summary(self):
        """Print model summary"""
        if self.model is None:
            self.build_model()
        self.model.summary()

    def save_model(self, path: str):
        """Save model to file"""
        if self.model is None:
            self.build_model()
        self.model.save(path)
        print(f"Model saved to {path}")

    @staticmethod
    def load_model(path: str):
        """Load model from file"""
        print(f"Loading model from {path}")
        return tf.keras.models.load_model(path)
