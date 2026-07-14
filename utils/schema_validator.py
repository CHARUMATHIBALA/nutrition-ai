"""
Schema Validator — Column-Level Contract Validation for Pipeline Outputs.

Declares the required columns and data types for:
  1. Food Nutrition Dataset (cleaned_dataset.csv)
  2. Clinical Disease Dataset (cleaned_disease_dataset.csv)

Calling validate_food_schema() or validate_disease_schema() raises a
SchemaValidationError with a detailed diff if the DataFrame does not
conform to the expected contract.

Used by:
  - datasets/dataset_engineering.py  (at end of each pipeline step)
  - verify_phase1.py                 (automated test suite)
  - Any downstream module that wants to assert data quality on load

Author: Antigravity AI
Date: July 2026
"""

import logging
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class SchemaValidationError(Exception):
    """Raised when a DataFrame does not conform to its declared schema."""
    pass


# ---------------------------------------------------------------------------
# Food Dataset Schema
# ---------------------------------------------------------------------------

# Maps column name → expected dtype category.
# 'numeric'  = any int or float dtype
# 'string'   = object (str) dtype
# 'binary'   = int/float with only 0/1 values
FOOD_SCHEMA: Dict[str, str] = {
    # Core identifiers
    "Dish Name":                "string",
    # Raw nutrition facts
    "Calories (kcal)":          "numeric",
    "Carbohydrates (g)":        "numeric",
    "Protein (g)":              "numeric",
    "Fats (g)":                 "numeric",
    "Free Sugar (g)":           "numeric",
    "Fibre (g)":                "numeric",
    "Sodium (mg)":              "numeric",
    "Calcium (mg)":             "numeric",
    "Iron (mg)":                "numeric",
    "Vitamin C (mg)":           "numeric",
    "Folate (µg)":              "numeric",
    # Phase 1 baseline engineered features
    "Calories_per_gram":        "numeric",
    "Protein_Ratio":            "numeric",
    "Fat_Ratio":                "numeric",
    "Carbohydrate_Ratio":       "numeric",
    "Fiber_Density":            "numeric",
    "Sugar_Density":            "numeric",
    "Sodium_Density":           "numeric",
    "Vitamin_Density":          "numeric",
    "Mineral_Density":          "numeric",
    # Phase 1 baseline dietary/lifestyle tags
    "low_carb":                 "binary",
    "high_protein":             "binary",
    "high_fiber":               "binary",
    "low_sodium":               "binary",
    "low_sugar":                "binary",
    "high_iron":                "binary",
    "calcium_rich":             "binary",
    "vitamin_c_rich":           "binary",
    "folate_rich":              "binary",
    "vegan":                    "binary",
    "vegetarian":               "binary",
    "gluten_free":              "binary",
    "diabetic_friendly":        "binary",
    "kidney_friendly":          "binary",
    "obesity_friendly":         "binary",
    # Phase 1 upgrade: new features
    "GI_proxy":                 "numeric",
    "NOVA_score":               "numeric",
    "Health_Score":             "numeric",
    "cuisine_type":             "string",
    "breakfast_suitable":       "binary",
    "lunch_suitable":           "binary",
    "dinner_suitable":          "binary",
    "snack_suitable":           "binary",
    "hypertension_friendly":    "binary",
    "heart_disease_friendly":   "binary",
}

# ---------------------------------------------------------------------------
# Disease Dataset Schema
# ---------------------------------------------------------------------------

DISEASE_SCHEMA: Dict[str, str] = {
    # Demographics
    "age":                      "numeric",
    "gender":                   "string",
    "bmi":                      "numeric",
    # Clinical labels
    "disease":                  "string",
    "severity":                 "string",
    "bmi_category":             "string",
    # Clinical markers (may have NaN — only checked for dtype)
    "HbA1c":                    "numeric",
    "blood glucose":            "numeric",
    "sodium":                   "numeric",
    "potassium":                "numeric",
    "BloodPressure":            "numeric",
    "SerumCreatinine":          "numeric",
    # Phase 1 baseline nutrition targets
    "BMR":                      "numeric",
    "TDEE":                     "numeric",
    "Target_Calories":          "numeric",
    "Target_Carbohydrates_g":   "numeric",
    "Target_Protein_g":         "numeric",
    "Target_Fat_g":             "numeric",
    "Limit_Sugar_g":            "numeric",
    "Limit_Sodium_mg":          "numeric",
    # Phase 1 upgrade: new clinical features
    "PAL":                      "numeric",
    "body_fat_pct":             "numeric",
    "metabolic_risk":           "binary",
    "comorbidity_score":        "numeric",
    "Target_VitaminD_IU":       "numeric",
    "Target_Potassium_mg":      "numeric",
    "Target_Phosphorus_mg":     "numeric",
    "Target_Magnesium_mg":      "numeric",
}


# ---------------------------------------------------------------------------
# Validation Engine
# ---------------------------------------------------------------------------

def _check_dtype(series: pd.Series, expected: str, col: str) -> Optional[str]:
    """
    Check that a single column matches its expected dtype category.

    Parameters:
    -----------
    series : pd.Series
        The column data to check.
    expected : str
        One of 'numeric', 'string', or 'binary'.
    col : str
        Column name (used in error messages).

    Returns:
    --------
    str or None
        An error message string, or None if validation passes.
    """
    if expected == "numeric":
        if not pd.api.types.is_numeric_dtype(series):
            return f"  '{col}': expected numeric, got {series.dtype}"

    elif expected == "string":
        if not pd.api.types.is_object_dtype(series):
            return f"  '{col}': expected string/object, got {series.dtype}"

    elif expected == "binary":
        if not pd.api.types.is_numeric_dtype(series):
            return f"  '{col}': expected binary (0/1 numeric), got {series.dtype}"
        unique_vals = set(series.dropna().unique())
        if not unique_vals.issubset({0, 1, 0.0, 1.0}):
            return (
                f"  '{col}': expected binary values {{0, 1}}, "
                f"found unexpected values: {unique_vals - {0, 1, 0.0, 1.0}}"
            )

    return None  # Passed


def _validate_schema(
    df: pd.DataFrame,
    schema: Dict[str, str],
    label: str,
    strict: bool = False,
) -> List[str]:
    """
    Validate a DataFrame against a schema dictionary.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame to validate.
    schema : dict
        Mapping of column name → expected dtype category.
    label : str
        Human-readable name for the dataset (used in error messages).
    strict : bool
        If True, also fail on unexpected extra columns.

    Returns:
    --------
    List[str]
        List of validation error messages. Empty list = passed.
    """
    errors: List[str] = []

    # 1. Check for missing required columns
    missing_cols = [col for col in schema if col not in df.columns]
    if missing_cols:
        errors.append(
            f"[{label}] Missing required columns ({len(missing_cols)}):\n"
            + "\n".join(f"  - {c}" for c in missing_cols)
        )

    # 2. Check dtype of present columns
    dtype_errors = []
    for col, expected_type in schema.items():
        if col in df.columns:
            err = _check_dtype(df[col], expected_type, col)
            if err:
                dtype_errors.append(err)

    if dtype_errors:
        errors.append(
            f"[{label}] Column dtype violations ({len(dtype_errors)}):\n"
            + "\n".join(dtype_errors)
        )

    # 3. Strict mode: flag unexpected extra columns
    if strict:
        extra_cols = [col for col in df.columns if col not in schema]
        if extra_cols:
            errors.append(
                f"[{label}] Unexpected extra columns ({len(extra_cols)}) "
                f"[strict mode]: {extra_cols}"
            )

    return errors


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def validate_food_schema(
    df: pd.DataFrame,
    strict: bool = False,
    raise_on_error: bool = True,
) -> bool:
    """
    Validate the food nutrition DataFrame against the declared schema.

    Parameters:
    -----------
    df : pd.DataFrame
        The cleaned food nutrition dataset to validate.
    strict : bool
        If True, extra columns beyond the schema will also be flagged.
    raise_on_error : bool
        If True (default), raises SchemaValidationError on failure.
        If False, logs warnings and returns False.

    Returns:
    --------
    bool
        True if validation passes, False if it fails (when raise_on_error=False).

    Raises:
    -------
    SchemaValidationError
        If validation fails and raise_on_error=True.
    """
    errors = _validate_schema(df, FOOD_SCHEMA, label="Food Dataset", strict=strict)

    if errors:
        report = "Schema validation FAILED for Food Dataset:\n" + "\n".join(errors)
        if raise_on_error:
            raise SchemaValidationError(report)
        logger.warning(report)
        return False

    logger.info(
        f"Food schema validation PASSED — {len(df)} rows, "
        f"{len(df.columns)} columns."
    )
    return True


def validate_disease_schema(
    df: pd.DataFrame,
    strict: bool = False,
    raise_on_error: bool = True,
) -> bool:
    """
    Validate the clinical disease DataFrame against the declared schema.

    Parameters:
    -----------
    df : pd.DataFrame
        The merged clinical disease dataset to validate.
    strict : bool
        If True, extra columns beyond the schema will also be flagged.
    raise_on_error : bool
        If True (default), raises SchemaValidationError on failure.
        If False, logs warnings and returns False.

    Returns:
    --------
    bool
        True if validation passes, False if it fails (when raise_on_error=False).

    Raises:
    -------
    SchemaValidationError
        If validation fails and raise_on_error=True.
    """
    errors = _validate_schema(df, DISEASE_SCHEMA, label="Disease Dataset", strict=strict)

    if errors:
        report = "Schema validation FAILED for Disease Dataset:\n" + "\n".join(errors)
        if raise_on_error:
            raise SchemaValidationError(report)
        logger.warning(report)
        return False

    logger.info(
        f"Disease schema validation PASSED — {len(df)} rows, "
        f"{len(df.columns)} columns."
    )
    return True


def get_food_schema() -> Dict[str, str]:
    """Return a copy of the food dataset schema for external inspection."""
    return dict(FOOD_SCHEMA)


def get_disease_schema() -> Dict[str, str]:
    """Return a copy of the disease dataset schema for external inspection."""
    return dict(DISEASE_SCHEMA)
