import pandas as pd
import numpy as np
import pickle
import os
from typing import Dict, List, Tuple, Optional
import random


class QLearningRecommender:
    def __init__(
        self,
        food_data_path: str,
        q_table_path: str = 'q_table.pkl',
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        exploration_rate: float = 0.1,
        exploration_decay: float = 0.995
    ):
        """
        Initialize Q-Learning based recommendation system
        
        Args:
            food_data_path: Path to nutrition food CSV
            q_table_path: Path to save/load Q-table
            learning_rate: Alpha, learning rate for Q updates
            discount_factor: Gamma, future reward discount factor
            exploration_rate: Epsilon, initial exploration rate
            exploration_decay: Rate at which epsilon decays
        """
        self.food_data = self._load_food_data(food_data_path)
        self.food_list = self.food_data['Dish Name'].tolist()
        self.n_foods = len(self.food_list)
        
        # Q Learning parameters
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = exploration_decay
        self.min_exploration_rate = 0.01
        
        # Path to save Q-table
        self.q_table_path = q_table_path
        
        # Initialize Q-table and state definitions
        self._init_state_space()
        self.q_table = self._load_q_table()
        
        # Track user history
        self.acceptance_history = []
        self.last_recommendation = None
        self.last_state = None
        
        # Load healthy food criteria
        self.healthy_food_mask = self._create_healthy_food_mask()
    
    def _load_food_data(self, path: str) -> pd.DataFrame:
        """Load food nutrition data"""
        try:
            return pd.read_csv(path)
        except UnicodeDecodeError:
            try:
                return pd.read_csv(path, encoding='latin1')
            except Exception:
                return pd.read_csv(path, encoding='cp1252')
    
    def _create_healthy_food_mask(self) -> np.ndarray:
        """
        Create a boolean mask indicating which foods are healthy
        
        Healthy food criteria (more lenient):
        - Low sugar (< 30g)
        - Low sodium (< 500mg)
        - Moderate protein (> 2g)
        - Moderate fiber (> 0.5g)
        """
        mask = np.zeros(self.n_foods, dtype=bool)
        
        for i in range(self.n_foods):
            row = self.food_data.iloc[i]
            # Get nutrient values (handling possible missing data)
            sugar = pd.to_numeric(row.get('Free Sugar (g)'), errors='coerce') or 0
            sodium = pd.to_numeric(row.get('Sodium (mg)'), errors='coerce') or 0
            protein = pd.to_numeric(row.get('Protein (g)'), errors='coerce') or 0
            fiber = pd.to_numeric(row.get('Fiber (g)'), errors='coerce') or 0
            
            # Replace NaN with 0
            sugar = 0 if pd.isna(sugar) else sugar
            sodium = 0 if pd.isna(sodium) else sodium
            protein = 0 if pd.isna(protein) else protein
            fiber = 0 if pd.isna(fiber) else fiber
            
            # Define healthy criteria (make fiber optional if missing)
            # If fiber is missing, just check other criteria
            if pd.isna(row.get('Fiber (g)')):
                is_healthy = (
                    sugar < 30 and
                    sodium < 500 and
                    protein > 2
                )
            else:
                is_healthy = (
                    sugar < 30 and
                    sodium < 500 and
                    protein > 2 and
                    fiber > 0.5
                )
            mask[i] = is_healthy
        
        return mask
    
    def _init_state_space(self):
        """Initialize possible state space"""
        # Possible states are combinations of:
        # - disease: ['diabetes', 'obesity', 'kidney', 'hypertension', 'heart_disease', 'none']
        # - severity: ['mild', 'moderate', 'severe', 'normal']
        # - region: ['north', 'south', 'east', 'west', 'central']
        # - meal_time: ['breakfast', 'lunch', 'dinner', 'snack']
        
        self.disease_options = ['diabetes', 'obesity', 'kidney', 'hypertension', 'heart_disease', 'none']
        self.severity_options = ['mild', 'moderate', 'severe', 'normal']
        self.region_options = ['north', 'south', 'east', 'west', 'central']
        self.meal_time_options = ['breakfast', 'lunch', 'dinner', 'snack']
        
        # Create a mapping from state tuple to index
        self.state_to_index = {}
        index = 0
        for d in self.disease_options:
            for s in self.severity_options:
                for r in self.region_options:
                    for m in self.meal_time_options:
                        self.state_to_index[(d, s, r, m)] = index
                        index += 1
        
        self.state_space_size = index
        print(f"State space initialized: {self.state_space_size} possible states")
    
    def _load_q_table(self) -> np.ndarray:
        """Load existing Q-table or create new one"""
        if os.path.exists(self.q_table_path):
            try:
                with open(self.q_table_path, 'rb') as f:
                    q_table = pickle.load(f)
                print(f"Loaded Q-table from {self.q_table_path}")
                return q_table
            except Exception as e:
                print(f"Could not load Q-table: {e}. Creating new one")
        
        # Initialize Q-table with small random values
        q_table = np.random.uniform(low=-1, high=1, size=(self.state_space_size, self.n_foods))
        return q_table
    
    def _save_q_table(self):
        """Save Q-table to file"""
        with open(self.q_table_path, 'wb') as f:
            pickle.dump(self.q_table, f)
    
    def _get_state_index(
        self,
        disease: str = 'none',
        severity: str = 'normal',
        region: str = 'central',
        meal_time: str = 'lunch'
    ) -> int:
        """
        Get state index from state components
        
        Args:
            disease: Disease type
            severity: Severity level
            region: Geographical region
            meal_time: Time of meal
            
        Returns:
            Integer index of this state in Q-table
        """
        # Normalize inputs
        disease = disease if disease in self.disease_options else 'none'
        severity = severity if severity in self.severity_options else 'normal'
        region = region if region in self.region_options else 'central'
        meal_time = meal_time if meal_time in self.meal_time_options else 'lunch'
        
        return self.state_to_index[(disease, severity, region, meal_time)]
    
    def select_action(
        self,
        state_index: int,
        food_mask: Optional[np.ndarray] = None
    ) -> int:
        """
        Select an action (food to recommend)
        
        Args:
            state_index: Current state index
            food_mask: Optional boolean array indicating valid foods
            
        Returns:
            Index of food to recommend
        """
        # Epsilon greedy exploration
        if random.uniform(0, 1) < self.exploration_rate:
            # Explore: random valid food
            if food_mask is None:
                valid_indices = list(range(self.n_foods))
            else:
                valid_indices = np.where(food_mask)[0].tolist()
            
            return random.choice(valid_indices)
        else:
            # Exploit: choose best Q-value food
            if food_mask is None:
                q_values = self.q_table[state_index]
            else:
                q_values = self.q_table[state_index].copy()
                # Set invalid foods to -infinity
                q_values[~food_mask] = -np.inf
            
            return np.argmax(q_values)
    
    def calculate_reward(
        self,
        food_idx: int,
        accepted: bool = True
    ) -> float:
        """
        Calculate reward based on user feedback and food healthiness
        
        Reward function:
        - Accepted: +10
        - Rejected: -5
        - Healthy Choice: +15
        - Unhealthy Choice: -10
        
        Args:
            food_idx: Index of food recommended
            accepted: Whether user accepted or rejected the recommendation
            
        Returns:
            Calculated reward value
        """
        reward = 0
        
        # Accept/reject reward
        if accepted:
            reward += 10
        else:
            reward -= 5
        
        # Healthy/unhealthy reward
        if self.healthy_food_mask[food_idx]:
            reward += 15
        else:
            reward -= 10
        
        return reward
    
    def update_q_table(
        self,
        previous_state_index: int,
        food_idx: int,
        reward: float,
        current_state_index: int
    ):
        """
        Update Q-table using Q-learning update rule
        
        Q(s, a) = Q(s, a) + α * [r + γ * max(Q(s', a')) - Q(s, a)]
        
        Args:
            previous_state_index: Index of previous state
            food_idx: Action taken (food index)
            reward: Received reward
            current_state_index: New state index
        """
        # Predict future reward
        future_max_q = np.max(self.q_table[current_state_index])
        
        # Q learning update formula
        self.q_table[previous_state_index, food_idx] = (
            self.q_table[previous_state_index, food_idx] +
            self.learning_rate * (
                reward + 
                self.discount_factor * future_max_q - 
                self.q_table[previous_state_index, food_idx]
            )
        )
        
        # Decay exploration rate
        self.exploration_rate = max(
            self.min_exploration_rate,
            self.exploration_rate * self.exploration_decay
        )
        
        # Save Q-table
        self._save_q_table()
    
    def recommend(
        self,
        disease: str = 'none',
        severity: str = 'normal',
        region: str = 'central',
        meal_time: str = 'lunch',
        top_k: int = 5,
        valid_foods: Optional[List[str]] = None
    ) -> List[Tuple[str, float]]:
        """
        Recommend top K foods
        
        Args:
            disease: User's disease
            severity: Severity of disease
            region: User's region
            meal_time: Meal time
            top_k: Number of recommendations to return
            valid_foods: Optional list of valid food names
            
        Returns:
            List of (food_name, q_value) tuples, sorted descending
        """
        state_index = self._get_state_index(disease, severity, region, meal_time)
        self.last_state = state_index
        
        # Create food mask
        food_mask = None
        if valid_foods:
            food_mask = np.zeros(self.n_foods, dtype=bool)
            for food in valid_foods:
                if food in self.food_list:
                    food_idx = self.food_list.index(food)
                    food_mask[food_idx] = True
        
        # Get Q values for all foods in state
        q_values = self.q_table[state_index].copy()
        
        if food_mask is not None:
            q_values[~food_mask] = -np.inf
        
        # Get top K indices
        top_indices = np.argsort(q_values)[::-1][:top_k]
        
        recommendations = []
        for idx in top_indices:
            if q_values[idx] != -np.inf:
                recommendations.append((self.food_list[idx], float(q_values[idx])))
        
        # Track last recommendation
        if recommendations:
            self.last_recommendation = self.food_list.index(recommendations[0][0])
        
        return recommendations
    
    def give_feedback(
        self,
        accepted: bool,
        next_disease: str = 'none',
        next_severity: str = 'normal',
        next_region: str = 'central',
        next_meal_time: str = 'lunch'
    ):
        """
        Process user feedback and update Q-table
        
        Args:
            accepted: Whether user accepted last recommendation
            next_disease: Disease for next state
            next_severity: Severity for next state
            next_region: Region for next state
            next_meal_time: Meal time for next state
        """
        if self.last_state is not None and self.last_recommendation is not None:
            # Calculate reward
            reward = self.calculate_reward(self.last_recommendation, accepted)
            
            # Get next state
            next_state_index = self._get_state_index(
                next_disease, next_severity, next_region, next_meal_time
            )
            
            # Update Q-table
            self.update_q_table(
                self.last_state,
                self.last_recommendation,
                reward,
                next_state_index
            )
            
            # Track in history
            self.acceptance_history.append({
                'food': self.food_list[self.last_recommendation],
                'accepted': accepted,
                'reward': reward
            })
            
            print(f"Feedback processed! Reward: {reward}")
        else:
            print("No previous recommendation to give feedback on!")
