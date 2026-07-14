import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import random
from typing import List, Dict, Tuple, Optional
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class SimulatedAnnealingOptimizer:
    def __init__(
        self,
        food_data_path: str,
        meal_items: int = 5,
        initial_temp: float = 1000.0,
        cooling_rate: float = 0.99,
        min_temp: float = 1e-3,
        max_iterations: int = 10000
    ):
        """
        Initialize Simulated Annealing Meal Optimizer
        
        Args:
            food_data_path: Path to food nutrition CSV
            meal_items: Number of items in meal plan
            initial_temp: Starting temperature
            cooling_rate: Temperature decay per iteration
            min_temp: Minimum temperature
            max_iterations: Maximum iterations per run
        """
        # Load food data
        self.food_data = self._load_food_data(food_data_path)
        self.food_names = self.food_data['Dish Name'].tolist()
        self.n_foods = len(self.food_names)
        
        # Optimization parameters
        self.meal_items = meal_items
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate
        self.min_temp = min_temp
        self.max_iterations = max_iterations
        
        # Weights for objective function (can be tuned)
        # All weights positive to maximize, with components normalized 0-100
        self.weights = {
            'nutrition': 1.5,
            'preference': 1.2,
            'acceptance': 1.0,
            'calories': 0.8,
            'disease_risk': 0.5,
            'sugar': 0.9,
            'sodium': 0.9,
            'cost': 0.3
        }
        
        # Placeholder for user preferences
        self.preferred_foods = []
        self.unpreferred_foods = []
        
        # Disease constraints
        self.disease_weights = {
            'diabetes': {'sugar': -2.0, 'carbs': -0.5, 'fiber': 1.0},
            'hypertension': {'sodium': -2.0},
            'kidney': {'sodium': -1.5, 'protein': -0.5, 'potassium': -1.0},
            'heart_disease': {'saturated_fat': -2.0, 'cholesterol': -1.5}
        }
        self.current_disease = None
        
    def _load_food_data(self, path: str) -> pd.DataFrame:
        """Load food nutrition data with proper encoding"""
        try:
            return pd.read_csv(path)
        except UnicodeDecodeError:
            try:
                return pd.read_csv(path, encoding='latin1')
            except Exception:
                return pd.read_csv(path, encoding='cp1252')
    
    def set_preferences(self, preferred: List[str] = None, unpreferred: List[str] = None):
        """Set user food preferences"""
        self.preferred_foods = preferred or []
        self.unpreferred_foods = unpreferred or []
    
    def set_disease(self, disease: str):
        """Set disease for risk calculation"""
        self.current_disease = disease.lower() if disease else None
    
    def calculate_nutrition_score(self, meal_indices: List[int]) -> float:
        """Calculate nutrition score based on protein, fiber, vitamins, minerals"""
        total_score = 0.0
        for idx in meal_indices:
            row = self.food_data.iloc[idx]
            
            protein = pd.to_numeric(row.get('Protein (g)', 0), errors='coerce')
            protein = 0 if pd.isna(protein) else protein
            
            fiber = pd.to_numeric(row.get('Fiber (g)', 0), errors='coerce')
            fiber = 0 if pd.isna(fiber) else fiber
            
            # Check for vitamin and mineral columns
            vitamin_cols = [col for col in row.index if 'Vitamin' in col]
            mineral_cols = [col for col in row.index if any(m in col for m in ['Calcium', 'Iron', 'Potassium'])]
            
            vitamins = 0
            for col in vitamin_cols:
                val = pd.to_numeric(row.get(col, 0), errors='coerce')
                if not pd.isna(val):
                    vitamins += val
            
            minerals = 0
            for col in mineral_cols:
                val = pd.to_numeric(row.get(col, 0), errors='coerce')
                if not pd.isna(val):
                    minerals += val
            
            protein_score = min((protein / 50.0) * 25, 25)
            fiber_score = min((fiber / 30.0) * 25, 25)
            vitamin_score = min((vitamins / 100.0) * 25, 25)
            mineral_score = min((minerals / 2000.0) * 25, 25)
            
            total_score += (
                protein_score +
                fiber_score +
                vitamin_score +
                mineral_score
            )
        
        return min(max(total_score / self.meal_items, 0.0), 100.0)
    
    def calculate_preference_score(self, meal_indices: List[int]) -> float:
        """Calculate preference score based on user's preferred/unpreferred foods"""
        score = 0.0
        for idx in meal_indices:
            food_name = self.food_names[idx]
            if food_name in self.preferred_foods:
                score += 20.0
            elif food_name in self.unpreferred_foods:
                score -= 30.0
            else:
                score += 10.0
        
        return min(max(score / self.meal_items, 0.0), 100.0)
    
    def calculate_acceptance_probability_score(self, meal_indices: List[int]) -> float:
        """Estimate acceptance probability based on food diversity and familiarity"""
        score = 0.0
        # For now, base on variety (different food types)
        # This could be enhanced with user history
        food_types = set()
        for idx in meal_indices:
            # Simple food type extraction
            name = self.food_names[idx].lower()
            if 'chicken' in name or 'fish' in name or 'meat' in name:
                food_types.add('protein')
            elif 'vegetable' in name or 'salad' in name:
                food_types.add('vegetable')
            elif 'fruit' in name:
                food_types.add('fruit')
            elif 'rice' in name or 'bread' in name or 'pulao' in name:
                food_types.add('carb')
        
        score += len(food_types) * 15
        return min(score, 100.0)
    
    def calculate_calories(self, meal_indices: List[int]) -> float:
        """Calculate total calories"""
        total = 0.0
        for idx in meal_indices:
            cal = pd.to_numeric(self.food_data.iloc[idx].get('Calories (kcal)', 0), errors='coerce') or 0
            total += cal
        return total
    
    def calculate_disease_risk(self, meal_indices: List[int]) -> float:
        """Calculate disease-specific risk"""
        if not self.current_disease or self.current_disease not in self.disease_weights:
            return 0.0
        
        risk = 0.0
        for idx in meal_indices:
            row = self.food_data.iloc[idx]
            for nutrient, weight in self.disease_weights[self.current_disease].items():
                # Find matching column in food data
                for col in row.index:
                    if nutrient.lower() in col.lower():
                        val = pd.to_numeric(row.get(col, 0), errors='coerce') or 0
                        risk += val * abs(weight)
        
        return risk
    
    def calculate_sugar(self, meal_indices: List[int]) -> float:
        """Calculate total sugar"""
        total = 0.0
        for idx in meal_indices:
            sugar = pd.to_numeric(self.food_data.iloc[idx].get('Free Sugar (g)', 0), errors='coerce') or 0
            total += sugar
        return total
    
    def calculate_sodium(self, meal_indices: List[int]) -> float:
        """Calculate total sodium"""
        total = 0.0
        for idx in meal_indices:
            sodium = pd.to_numeric(self.food_data.iloc[idx].get('Sodium (mg)', 0), errors='coerce') or 0
            total += sodium
        return total
    
    def calculate_cost(self, meal_indices: List[int]) -> float:
        """Calculate estimated cost (placeholder)"""
        # Estimate cost based on calories and ingredients (placeholder)
        # In real life, you'd have actual cost data
        total = 0.0
        for idx in meal_indices:
            cal = pd.to_numeric(self.food_data.iloc[idx].get('Calories (kcal)', 0), errors='coerce') or 0
            # $1 per 500 calories, roughly
            total += (cal / 500.0) * 1.0
        return total
    
    def objective_function(self, meal_indices: List[int]) -> float:
        """
        Combine all objectives into a single score
        
        Maximize: Nutrition, Preference, Acceptance
        Minimize: Calories, Disease Risk, Sugar, Sodium, Cost
        """
        # Get all components
        nutrition = self.calculate_nutrition_score(meal_indices)
        preference = self.calculate_preference_score(meal_indices)
        acceptance = self.calculate_acceptance_probability_score(meal_indices)
        calories = self.calculate_calories(meal_indices)
        disease_risk = self.calculate_disease_risk(meal_indices)
        sugar = self.calculate_sugar(meal_indices)
        sodium = self.calculate_sodium(meal_indices)
        cost = self.calculate_cost(meal_indices)
        
        # Normalize minimization targets (invert them so higher is better)
        max_calories = 3000.0 * self.meal_items  # 3000 per meal is max
        normalized_calories = max(0.0, 100.0 - (calories / max_calories) * 100.0)
        
        max_sugar = 100.0 * self.meal_items
        normalized_sugar = max(0.0, 100.0 - (sugar / max_sugar) * 100.0)
        
        max_sodium = 5000.0 * self.meal_items
        normalized_sodium = max(0.0, 100.0 - (sodium / max_sodium) * 100.0)
        
        max_cost = 20.0 * self.meal_items
        normalized_cost = max(0.0, 100.0 - (cost / max_cost) * 100.0)
        
        max_disease_risk = 1000.0
        normalized_disease_risk = max(0.0, 100.0 - (disease_risk / max_disease_risk) * 100.0)
        
        # Weighted sum
        total_score = (
            self.weights['nutrition'] * nutrition +
            self.weights['preference'] * preference +
            self.weights['acceptance'] * acceptance +
            self.weights['calories'] * normalized_calories +
            self.weights['disease_risk'] * normalized_disease_risk +
            self.weights['sugar'] * normalized_sugar +
            self.weights['sodium'] * normalized_sodium +
            self.weights['cost'] * normalized_cost
        )
        
        return total_score
    
    def generate_initial_meal(self) -> List[int]:
        """Generate initial random meal plan"""
        return random.sample(range(self.n_foods), self.meal_items)
    
    def generate_neighbor(self, current_meal: List[int]) -> List[int]:
        """
        Generate a neighboring meal plan
        
        Neighbor generation strategies (randomly pick one):
        1. Swap one food item with another
        2. Replace one food item with a random new one
        3. Swap two items in the meal
        
        Returns:
            New neighboring meal plan
        """
        new_meal = current_meal.copy()
        strategy = random.randint(1, 3)
        
        if strategy == 1:
            # Swap one item with a new food not in the current meal
            idx = random.randint(0, self.meal_items - 1)
            available_foods = list(set(range(self.n_foods)) - set(current_meal))
            if available_foods:
                new_meal[idx] = random.choice(available_foods)
        
        elif strategy == 2:
            # Replace one item with random food
            idx = random.randint(0, self.meal_items - 1)
            new_food = random.randint(0, self.n_foods - 1)
            while new_food in new_meal:
                new_food = random.randint(0, self.n_foods - 1)
            new_meal[idx] = new_food
        
        elif strategy == 3:
            # Swap two items in the meal
            idx1, idx2 = random.sample(range(self.meal_items), 2)
            new_meal[idx1], new_meal[idx2] = new_meal[idx2], new_meal[idx1]
        
        return new_meal
    
    def acceptance_probability(self, old_score: float, new_score: float, temp: float) -> float:
        """
        Calculate probability of accepting a worse solution
        
        Probability = exp( (new_score - old_score) / temp )
        If new_score > old_score, probability is 1.0
        """
        if new_score > old_score:
            return 1.0
        return np.exp((new_score - old_score) / temp)
    
    def optimize(self, save_graph: bool = True, graph_path: str = "optimization_history.png") -> Tuple[List[str], List[float], Dict]:
        """
        Run Simulated Annealing optimization
        
        Args:
            save_graph: Whether to save optimization graph
            graph_path: Path to save graph
            
        Returns:
            Tuple of (best meal plan, score history, detailed metrics)
        """
        # Initialize
        current_meal = self.generate_initial_meal()
        current_score = self.objective_function(current_meal)
        
        best_meal = current_meal.copy()
        best_score = current_score
        
        temp = self.initial_temp
        iterations = 0
        
        score_history = [current_score]
        
        print("=" * 80)
        print("SIMULATED ANNEALING MEAL PLAN OPTIMIZATION")
        print("=" * 80)
        
        while temp > self.min_temp and iterations < self.max_iterations:
            # Generate neighbor
            neighbor_meal = self.generate_neighbor(current_meal)
            neighbor_score = self.objective_function(neighbor_meal)
            
            # Calculate acceptance probability
            prob = self.acceptance_probability(current_score, neighbor_score, temp)
            
            # Accept or reject
            if random.random() < prob:
                current_meal = neighbor_meal
                current_score = neighbor_score
                
                # Update best
                if current_score > best_score:
                    best_meal = current_meal.copy()
                    best_score = current_score
            
            # Update score history
            score_history.append(current_score)
            
            # Cool down
            temp *= self.cooling_rate
            iterations += 1
            
            # Print progress every 1000 iterations
            if iterations % 1000 == 0:
                print(f"Iteration {iterations:6d}, Temperature: {temp:.6f}, Best Score: {best_score:.4f}")
        
        print("\nOptimization complete!")
        print(f"Best Score: {best_score:.4f}")
        print(f"Total Iterations: {iterations}")
        print(f"Final Temperature: {temp:.8f}")
        
        # Calculate detailed metrics for best meal
        detailed_metrics = {
            'nutrition_score': self.calculate_nutrition_score(best_meal),
            'preference_score': self.calculate_preference_score(best_meal),
            'acceptance_score': self.calculate_acceptance_probability_score(best_meal),
            'calories': self.calculate_calories(best_meal),
            'disease_risk': self.calculate_disease_risk(best_meal),
            'sugar': self.calculate_sugar(best_meal),
            'sodium': self.calculate_sodium(best_meal),
            'cost': self.calculate_cost(best_meal)
        }
        
        # Save optimization graph
        if save_graph:
            self._save_optimization_graph(score_history, graph_path)
        
        # Get food names for best meal
        best_meal_names = [self.food_names[idx] for idx in best_meal]
        
        return best_meal_names, score_history, detailed_metrics
    
    def _save_optimization_graph(self, score_history: List[float], graph_path: str):
        """Save optimization graph showing score over iterations"""
        plt.figure(figsize=(12, 6))
        plt.plot(score_history, label='Objective Function Score', linewidth=2)
        
        # Add a smoothed line for trend
        if len(score_history) > 100:
            window = len(score_history) // 50
            window = max(window, 5)
            smoothed = pd.Series(score_history).rolling(window=window, min_periods=1).mean()
            plt.plot(smoothed, label=f'Smoothed (window={window})', color='orange', linewidth=2)
        
        plt.title('Simulated Annealing Optimization History', fontsize=14)
        plt.xlabel('Iteration', fontsize=12)
        plt.ylabel('Objective Function Score', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.legend(fontsize=10)
        
        # Create directory if needed
        directory = os.path.dirname(graph_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        
        plt.savefig(graph_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Optimization graph saved to {graph_path}")


def main():
    """Example usage"""
    # Paths
    food_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'datasets',
        'Indian_Food_Nutrition_Processed.csv'
    )
    
    graph_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'optimization_history.png'
    )
    
    # Initialize optimizer
    optimizer = SimulatedAnnealingOptimizer(
        food_data_path=food_path,
        meal_items=5,
        initial_temp=1000.0,
        cooling_rate=0.99,
        max_iterations=10000
    )
    
    # Set preferences and disease
    optimizer.set_preferences(
        preferred=['Chicken sweet corn soup', 'Roast chicken', 'Fruit salad'],
        unpreferred=['Gulab jamun', 'Jalebi']
    )
    optimizer.set_disease('diabetes')
    
    # Run optimization
    best_meal, score_history, metrics = optimizer.optimize(
        save_graph=True,
        graph_path=graph_path
    )
    
    print("\n" + "=" * 80)
    print("OPTIMIZED MEAL PLAN")
    print("=" * 80)
    for i, food in enumerate(best_meal, 1):
        print(f"{i:2d}. {food}")
    
    print("\n" + "=" * 80)
    print("DETAILED METRICS")
    print("=" * 80)
    for key, value in metrics.items():
        if key in ['nutrition_score', 'preference_score', 'acceptance_score']:
            print(f"{key.replace('_', ' ').title()}: {value:.2f}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value:.2f}")


if __name__ == "__main__":
    main()
