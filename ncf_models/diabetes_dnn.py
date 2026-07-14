import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, callbacks
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    confusion_matrix, classification_report, roc_curve, auc,
    precision_score, recall_score, f1_score, accuracy_score
)
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)


class DiabetesDNN:
    """Deep Neural Network for Diabetes Severity Prediction"""
    
    def __init__(self, input_dim, num_classes):
        """
        Initialize the DNN model
        
        Parameters:
        -----------
        input_dim : int
            Number of input features
        num_classes : int
            Number of output classes (severity levels)
        """
        self.input_dim = input_dim
        self.num_classes = num_classes
        self.model = None
        self.history = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
    def build_model(self, hidden_units=[128, 64, 32], dropout_rate=0.3):
        """
        Build the neural network architecture
        
        Parameters:
        -----------
        hidden_units : list
            List of hidden layer units
        dropout_rate : float
            Dropout rate for regularization
        """
        self.model = keras.Sequential([
            layers.Input(shape=(self.input_dim,)),
            layers.Dense(hidden_units[0], activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(dropout_rate),
            
            layers.Dense(hidden_units[1], activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(dropout_rate),
            
            layers.Dense(hidden_units[2], activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(dropout_rate),
            
            layers.Dense(16, activation='relu'),
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy', 
                    keras.metrics.Precision(name='precision'),
                    keras.metrics.Recall(name='recall')]
        )
        
        print("\nModel Architecture:")
        self.model.summary()
        
        return self.model
    
    def train(self, X_train, y_train, X_val, y_val, 
              epochs=100, batch_size=32, early_stopping_patience=15):
        """
        Train the model with callbacks
        
        Parameters:
        -----------
        X_train, y_train : Training data
        X_val, y_val : Validation data
        epochs : int
            Maximum number of epochs
        batch_size : int
            Batch size for training
        early_stopping_patience : int
            Patience for early stopping
        """
        # Create callbacks
        checkpoint_path = 'saved_models/diabetes_model_checkpoint.keras'
        
        callbacks_list = [
            # Early stopping
            callbacks.EarlyStopping(
                monitor='val_loss',
                patience=early_stopping_patience,
                restore_best_weights=True,
                verbose=1
            ),
            # Model checkpointing
            callbacks.ModelCheckpoint(
                filepath=checkpoint_path,
                monitor='val_loss',
                save_best_only=True,
                verbose=1
            ),
            # Reduce learning rate on plateau
            callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]
        
        print(f"\nTraining model for max {epochs} epochs...")
        print(f"Batch size: {batch_size}")
        print(f"Early stopping patience: {early_stopping_patience}")
        
        self.history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks_list,
            verbose=1
        )
        
        return self.history
    
    def evaluate(self, X_test, y_test):
        """
        Evaluate the model on test data
        
        Parameters:
        -----------
        X_test, y_test : Test data
        
        Returns:
        --------
        dict : Dictionary of evaluation metrics
        """
        print("\n" + "="*60)
        print("MODEL EVALUATION")
        print("="*60)
        
        # Get predictions
        y_pred_proba = self.model.predict(X_test, verbose=0)
        y_pred = np.argmax(y_pred_proba, axis=1)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted')
        recall = recall_score(y_test, y_pred, average='weighted')
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        # Print metrics
        print(f"\nTest Accuracy: {accuracy:.4f}")
        print(f"Precision (weighted): {precision:.4f}")
        print(f"Recall (weighted): {recall:.4f}")
        print(f"F1 Score (weighted): {f1:.4f}")
        
        # Classification report
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': cm,
            'y_pred_proba': y_pred_proba,
            'y_pred': y_pred
        }
        
        return metrics
    
    def plot_training_history(self):
        """Plot training history"""
        if self.history is None:
            print("No training history available. Train the model first.")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Loss
        axes[0, 0].plot(self.history.history['loss'], label='Train Loss')
        axes[0, 0].plot(self.history.history['val_loss'], label='Val Loss')
        axes[0, 0].set_title('Model Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Accuracy
        axes[0, 1].plot(self.history.history['accuracy'], label='Train Accuracy')
        axes[0, 1].plot(self.history.history['val_accuracy'], label='Val Accuracy')
        axes[0, 1].set_title('Model Accuracy')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Accuracy')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # Precision
        axes[1, 0].plot(self.history.history['precision'], label='Train Precision')
        axes[1, 0].plot(self.history.history['val_precision'], label='Val Precision')
        axes[1, 0].set_title('Model Precision')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Precision')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # Recall
        axes[1, 1].plot(self.history.history['recall'], label='Train Recall')
        axes[1, 1].plot(self.history.history['val_recall'], label='Val Recall')
        axes[1, 1].set_title('Model Recall')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Recall')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('notebooks/diabetes_training_history.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_confusion_matrix(self, cm, class_names=None):
        """Plot confusion matrix"""
        if class_names is None:
            class_names = [f'Class {i}' for i in range(len(cm))]
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=class_names, yticklabels=class_names)
        plt.title('Confusion Matrix - Diabetes Severity Prediction')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig('notebooks/diabetes_confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def save_model(self, filepath='saved_models/diabetes_model.keras'):
        """
        Save the trained model
        
        Parameters:
        -----------
        filepath : str
            Path to save the model
        """
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        self.model.save(filepath)
        print(f"\nModel saved to: {filepath}")
        
        # Save model architecture as JSON
        model_json = self.model.to_json()
        json_path = filepath.replace('.keras', '_architecture.json')
        with open(json_path, 'w') as json_file:
            json_file.write(model_json)
        print(f"Model architecture saved to: {json_path}")


def load_and_preprocess_data(filepath):
    """
    Load and preprocess diabetes dataset for severity prediction
    
    Parameters:
    -----------
    filepath : str
        Path to the dataset file
    
    Returns:
    --------
    X_train, X_val, X_test, y_train, y_val, y_test : Split and scaled data
    """
    print(f"Loading dataset from {filepath}...")
    
    # Load dataset
    if filepath.endswith('.xlsx') or filepath.endswith('.xls'):
        df = pd.read_excel(filepath)
    else:
        df = pd.read_csv(filepath)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Use 'severity' as target column (dataset already contains severity levels)
    target_col = 'severity'
    
    # Handle missing values in severity
    df = df.dropna(subset=[target_col])
    
    # Encode target variable
    le = LabelEncoder()
    y = le.fit_transform(df[target_col])
    
    print(f"\nTarget column: {target_col}")
    print(f"Target classes (severity levels): {le.classes_}")
    print(f"Number of severity levels: {len(le.classes_)}")
    print(f"Class distribution: {pd.Series(y).value_counts().to_dict()}")
    
    # Select features (exclude target and disease)
    feature_cols = [col for col in df.columns if col not in [target_col, 'disease']]
    X = df[feature_cols].copy()
    
    # Encode categorical features
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    for col in categorical_cols:
        X[col] = LabelEncoder().fit_transform(X[col].astype(str))
    
    print(f"\nFeature columns: {feature_cols}")
    print(f"Feature shape: {X.shape}")
    
    # Train-test split (80-20)
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train-validation split (80-20 of remaining)
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=0.2, random_state=42, stratify=y_temp
    )
    
    print(f"\nData split:")
    print(f"  Training: {X_train.shape[0]} samples")
    print(f"  Validation: {X_val.shape[0]} samples")
    print(f"  Testing: {X_test.shape[0]} samples")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    X_test_scaled = scaler.transform(X_test)
    
    print("\nFeature scaling completed using StandardScaler")
    
    return (X_train_scaled, X_val_scaled, X_test_scaled, 
            y_train, y_val, y_test, scaler, le)


def main():
    """Main training pipeline"""
    
    print("="*80)
    print("DIABETES SEVERITY PREDICTION - DEEP NEURAL NETWORK")
    print("="*80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load and preprocess data
    filepath = 'datasets/diabetes_prediction_dataset.csv.xlsx'
    X_train, X_val, X_test, y_train, y_val, y_test, scaler, label_encoder = \
        load_and_preprocess_data(filepath)
    
    # Initialize model
    input_dim = X_train.shape[1]
    num_classes = len(label_encoder.classes_)
    print(f"\nInput dimension: {input_dim}")
    print(f"Number of severity classes: {num_classes}")
    
    diabetes_dnn = DiabetesDNN(input_dim, num_classes)
    
    # Build model
    diabetes_dnn.build_model(hidden_units=[128, 64, 32], dropout_rate=0.3)
    
    # Train model
    diabetes_dnn.train(
        X_train, y_train, 
        X_val, y_val,
        epochs=100,
        batch_size=32,
        early_stopping_patience=15
    )
    
    # Plot training history
    diabetes_dnn.plot_training_history()
    
    # Evaluate model
    metrics = diabetes_dnn.evaluate(X_test, y_test)
    
    # Plot confusion matrix
    diabetes_dnn.plot_confusion_matrix(metrics['confusion_matrix'], 
                                      class_names=label_encoder.classes_)
    
    # Save model
    diabetes_dnn.save_model('saved_models/diabetes_model.keras')
    
    # Print final summary
    print("\n" + "="*80)
    print("TRAINING COMPLETED")
    print("="*80)
    print(f"Final Test Accuracy: {metrics['accuracy']:.4f}")
    print(f"Final Test Precision: {metrics['precision']:.4f}")
    print(f"Final Test Recall: {metrics['recall']:.4f}")
    print(f"Final Test F1 Score: {metrics['f1_score']:.4f}")
    print(f"Model saved to: saved_models/diabetes_model.keras")
    print("="*80)
    
    return diabetes_dnn


if __name__ == "__main__":
    model = main()
