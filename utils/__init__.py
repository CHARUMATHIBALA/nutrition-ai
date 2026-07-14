"""
Utils package for Personalized Nutrition and Exercise Recommendation System.

Provides shared utilities:
- data_loader    : Unified food and disease dataset loading with DB/CSV fallback.
- schema_validator: Column-level contract validation for pipeline outputs.

Author: Antigravity AI
Date: July 2026
"""

from .data_loader import load_food_data, load_disease_data
from .schema_validator import validate_food_schema, validate_disease_schema

__all__ = [
    "load_food_data",
    "load_disease_data",
    "validate_food_schema",
    "validate_disease_schema",
]
