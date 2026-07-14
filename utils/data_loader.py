"""
Unified Data Loader Utility — Single Source of Truth for Dataset I/O.

This module eliminates the copy-pasted `_load_food_data` function that previously
existed in three separate files:
  - recommendation/nutrition_recommender.py
  - recommendation/recommendation.py
  - recommendation/rl_model.py

All three now import from this module. The load chain is:
  1. Try MySQL/SQLite via SQLAlchemy engine (database/db.py)
  2. Fall back to local CSV file path provided

Design Principles:
  - Single Responsibility: Only handles I/O — no transformation logic.
  - Open/Closed: New database backends can be added without modifying callers.
  - DRY: One load function used by every module in the system.

Author: Antigravity AI
Date: July 2026
"""

import os
import sys
import logging
import pandas as pd
from typing import Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

# SQL query to load food data from the normalized relational schema.
# Aliases match the column names expected by the downstream recommender systems.
_FOOD_SQL_QUERY = """
    SELECT
        f.dish_name                 AS `Dish Name`,
        n.calories                  AS `Calories (kcal)`,
        n.carbohydrates             AS `Carbohydrates (g)`,
        n.protein                   AS `Protein (g)`,
        n.fats                      AS `Fats (g)`,
        n.free_sugar                AS `Free Sugar (g)`,
        n.fibre                     AS `Fibre (g)`,
        n.sodium                    AS `Sodium (mg)`,
        n.calcium                   AS `Calcium (mg)`,
        n.iron                      AS `Iron (mg)`,
        n.vitamin_c                 AS `Vitamin C (mg)`,
        n.folate                    AS `Folate (µg)`,
        f.energy_density            AS `Energy_Density`,
        f.protein_carb_ratio        AS `Protein_Carb_Ratio`,
        f.fiber_carb_ratio          AS `Fiber_Carb_Ratio`,
        f.nutrient_density_score    AS `Nutrient_Density_Score`,
        f.vegan                     AS `vegan`,
        f.vegetarian                AS `vegetarian`,
        f.gluten_free               AS `gluten_free`,
        f.diabetic_friendly         AS `diabetic_friendly`,
        f.hypertension_friendly     AS `hypertension_friendly`,
        f.kidney_friendly           AS `kidney_friendly`,
        f.obesity_friendly          AS `obesity_friendly`,
        f.heart_disease_friendly    AS `heart_disease_friendly`
    FROM food_items f
    JOIN nutrition_facts n ON f.id = n.food_id
"""


def _try_db_load(query: str, label: str) -> Optional[pd.DataFrame]:
    """
    Attempt to load a DataFrame from the configured database engine.

    Adds parent directory to sys.path so database.db can be resolved
    regardless of the calling module's working directory.

    Parameters:
    -----------
    query : str
        SQL SELECT query to execute.
    label : str
        Human-readable label for logging (e.g. 'food', 'disease').

    Returns:
    --------
    pd.DataFrame or None
        Loaded data, or None if the database is unavailable.
    """
    try:
        # Ensure the project root is in the path
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if project_root not in sys.path:
            sys.path.insert(0, project_root)

        from database.db import engine  # type: ignore

        with engine.connect() as conn:
            df = pd.read_sql(query, conn)

        if df.empty:
            logger.warning(f"DB query for '{label}' returned an empty result set.")
            return None

        logger.info(f"Loaded '{label}' data from database: {df.shape}")
        return df

    except Exception as exc:
        logger.warning(f"DB load for '{label}' failed ({exc}). Will fall back to file.")
        return None


def _load_from_file(path: str, label: str) -> pd.DataFrame:
    """
    Load a DataFrame from a local CSV or Excel file.

    Parameters:
    -----------
    path : str
        Absolute or relative path to the data file.
    label : str
        Human-readable label for logging.

    Returns:
    --------
    pd.DataFrame
        Loaded data.

    Raises:
    -------
    FileNotFoundError
        If the file does not exist at the given path.
    ValueError
        If the file extension is not supported.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Data file for '{label}' not found at: {path}. "
            "Run datasets/dataset_engineering.py to regenerate."
        )

    ext = os.path.splitext(path)[1].lower()

    if ext in ('.xlsx', '.xls'):
        df = pd.read_excel(path)
        logger.info(f"Loaded '{label}' from Excel file: {path} {df.shape}")
        return df

    if ext == '.csv':
        # Try UTF-8 first; fall back to Latin-1 for legacy encoded files
        for encoding in ('utf-8', 'latin1'):
            try:
                df = pd.read_csv(path, encoding=encoding)
                logger.info(
                    f"Loaded '{label}' from CSV ({encoding}): {path} {df.shape}"
                )
                return df
            except UnicodeDecodeError:
                continue
        raise ValueError(f"Could not decode CSV at {path} with utf-8 or latin1.")

    raise ValueError(
        f"Unsupported file extension '{ext}' for '{label}'. Use .csv, .xlsx, or .xls."
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def load_food_data(csv_path: str) -> pd.DataFrame:
    """
    Load food nutrition data using a database-first, file-fallback strategy.

    Priority:
      1. MySQL/SQLite via SQLAlchemy (database/db.py engine).
      2. Local CSV file at `csv_path`.

    Parameters:
    -----------
    csv_path : str
        Path to the cleaned food nutrition CSV (fallback source).

    Returns:
    --------
    pd.DataFrame
        Food nutrition dataset with all expected columns.

    Raises:
    -------
    FileNotFoundError
        If the database is unavailable AND the CSV does not exist.
    """
    df = _try_db_load(_FOOD_SQL_QUERY, label="food")
    if df is not None:
        return df

    logger.info(f"Falling back to file: {csv_path}")
    return _load_from_file(csv_path, label="food")


def load_disease_data(csv_path: str) -> pd.DataFrame:
    """
    Load the merged clinical disease dataset from a local CSV file.

    Unlike food data, the disease dataset is not stored in the normalized
    relational schema — it is a pre-processed analytical dataset used for
    severity classification training and TDEE target synthesis.

    Parameters:
    -----------
    csv_path : str
        Path to the cleaned disease CSV (cleaned_disease_dataset.csv).

    Returns:
    --------
    pd.DataFrame
        Merged clinical patient dataset.

    Raises:
    -------
    FileNotFoundError
        If the CSV does not exist.
    """
    logger.info(f"Loading disease dataset from: {csv_path}")
    return _load_from_file(csv_path, label="disease")
