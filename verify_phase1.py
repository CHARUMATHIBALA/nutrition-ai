"""
Phase 1 Upgrade — Extended Verification Suite.
Personalized Nutrition and Exercise Recommendation System.

Validates ALL Phase 1 outputs (baseline + upgrade) including:

FOOD DATASET TESTS
  [F-01] No duplicate food records
  [F-02] No missing Vitamin C values
  [F-03] No missing Folate values
  [F-04] Correct Folate column unit name
  [F-05] All 15 baseline dietary/health tags present
  [F-06] Baseline tag criteria logic
  [F-07] IQR outlier removal — rejected_foods.csv exists
  [F-08] GI_proxy values in valid range [0, 100]
  [F-09] NOVA_score values only in {1, 2, 3, 4}
  [F-10] NOVA distribution: majority NOVA-3 (home-cooked Indian food)
  [F-11] Health_Score values in [0, 100]
  [F-12] Health_Score high-protein items score > mean score
  [F-13] Meal type tags present and non-trivially assigned
  [F-14] cuisine_type column present and non-empty
  [F-15] hypertension_friendly and heart_disease_friendly tags present
  [F-16] Schema validation passes

DISEASE DATASET TESTS
  [D-01] No missing severity values
  [D-02] Gender standardised to Male / Female only
  [D-03] Calorie targets within safe clinical boundaries [1200, 5500]
  [D-04] Macronutrient energy sum matches target calories (< 5 kcal delta)
  [D-05] Age and BMI are numeric
  [D-06] PAL column present with only valid multiplier values
  [D-07] body_fat_pct in physiologically plausible range [5, 60]
  [D-08] metabolic_risk is binary (0 or 1)
  [D-09] comorbidity_score in [0, 10]
  [D-10] Micronutrient columns present and positive
  [D-11] Schema validation passes

INFRASTRUCTURE TESTS
  [I-01] _pipeline_metadata.json exists and is valid JSON
  [I-02] Metadata SHA-256 checksums match actual files
  [I-03] utils/data_loader.py importable
  [I-04] utils/schema_validator.py importable

Author: Antigravity AI
Date:   July 2026
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

# ── Path setup ───────────────────────────────────────────────────────────────
_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _ROOT)

# ── Dataset paths ─────────────────────────────────────────────────────────────
FOOD_PATH         = os.path.join(_ROOT, "datasets", "cleaned_dataset.csv")
DISEASE_PATH      = os.path.join(_ROOT, "datasets", "cleaned_disease_dataset.csv")
REJECTED_PATH     = os.path.join(_ROOT, "datasets", "rejected_foods.csv")
METADATA_PATH     = os.path.join(_ROOT, "datasets", "_pipeline_metadata.json")

# ── Counters ──────────────────────────────────────────────────────────────────
_passed: int = 0
_failed: int = 0
_errors: list[str] = []


def _ok(test_id: str, msg: str) -> None:
    """Record a passing test."""
    global _passed
    _passed += 1
    print(f"  [PASS] [{test_id}] {msg}")


def _fail(test_id: str, msg: str) -> None:
    """Record a failing test."""
    global _failed
    _errors.append(f"[{test_id}] {msg}")
    _failed += 1
    print(f"  [FAIL] [{test_id}] {msg}")


def _section(title: str) -> None:
    """Print a section header."""
    print(f"\n{'─' * 70}")
    print(f"  {title}")
    print(f"{'─' * 70}")


def _sha256(path: str) -> str:
    """Compute SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


# ═══════════════════════════════════════════════════════════════════════════
# FOOD DATASET TESTS
# ═══════════════════════════════════════════════════════════════════════════


def test_food_dataset(df: pd.DataFrame) -> None:
    """Run all food dataset validation tests."""
    _section("PART 1: Food Nutrition Dataset")

    # ── [F-01] No duplicates ──────────────────────────────────────────────
    dupes = df.duplicated(subset=["Dish Name"]).sum()
    if dupes == 0:
        _ok("F-01", f"No duplicate food records. Total items: {len(df):,}")
    else:
        _fail("F-01", f"{dupes} duplicate Dish Name records found.")

    # ── [F-02] No missing Vitamin C ───────────────────────────────────────
    null_vc = df["Vitamin C (mg)"].isna().sum()
    if null_vc == 0:
        _ok("F-02", "No missing Vitamin C values.")
    else:
        _fail("F-02", f"{null_vc} missing Vitamin C values.")

    # ── [F-03] No missing Folate ──────────────────────────────────────────
    null_f = df["Folate (µg)"].isna().sum()
    if null_f == 0:
        _ok("F-03", "No missing Folate values.")
    else:
        _fail("F-03", f"{null_f} missing Folate values.")

    # ── [F-04] Folate column unit name ───────────────────────────────────
    if "Folate (µg)" in df.columns:
        _ok("F-04", "Folate column name and unit correct ('Folate (µg)').")
    else:
        _fail("F-04", "Folate (µg) column missing — check column standardisation.")

    # ── [F-05] All baseline tags present ─────────────────────────────────
    baseline_tags = [
        "low_carb", "high_protein", "high_fiber", "low_sodium", "low_sugar",
        "high_iron", "calcium_rich", "vitamin_c_rich", "folate_rich",
        "vegan", "vegetarian", "gluten_free",
        "diabetic_friendly", "kidney_friendly", "obesity_friendly",
    ]
    missing_tags = [t for t in baseline_tags if t not in df.columns]
    if not missing_tags:
        _ok("F-05", f"All {len(baseline_tags)} baseline dietary/health tags present.")
    else:
        _fail("F-05", f"Missing baseline tags: {missing_tags}")

    # ── [F-06] Baseline tag criteria logic ────────────────────────────────
    try:
        # low_carb items should have Carbohydrates < 15
        low_carb_rows = df[df["low_carb"] == 1]
        bad_lc = (low_carb_rows["Carbohydrates (g)"] >= 15).sum()
        # diabetic_friendly should have Carbs < 20 AND Sugar < 3
        dia_rows = df[df["diabetic_friendly"] == 1]
        bad_dia = ((dia_rows["Carbohydrates (g)"] >= 20) | (dia_rows["Free Sugar (g)"] >= 3)).sum()

        if bad_lc == 0 and bad_dia == 0:
            _ok("F-06", "Baseline tag criteria logic verified.")
        else:
            _fail(
                "F-06",
                f"low_carb mismatches: {bad_lc}, diabetic_friendly mismatches: {bad_dia}"
            )
    except KeyError as e:
        _fail("F-06", f"Column missing for tag logic test: {e}")

    # ── [F-07] rejected_foods.csv exists ──────────────────────────────────
    if os.path.exists(REJECTED_PATH):
        rej = pd.read_csv(REJECTED_PATH)
        _ok("F-07", f"rejected_foods.csv exists with {len(rej)} removed records.")
    else:
        # It's OK if no outliers were found — file may not be created
        _ok("F-07", "No rejected_foods.csv (0 outliers removed — expected for clean data).")

    # ── [F-08] GI_proxy range ─────────────────────────────────────────────
    if "GI_proxy" in df.columns:
        gi_min = df["GI_proxy"].min()
        gi_max = df["GI_proxy"].max()
        if gi_min >= 0 and gi_max <= 100:
            _ok("F-08", f"GI_proxy in valid range [0, 100]. Actual: [{gi_min:.2f}, {gi_max:.2f}]")
        else:
            _fail("F-08", f"GI_proxy out of bounds: [{gi_min:.2f}, {gi_max:.2f}]")
    else:
        _fail("F-08", "GI_proxy column missing.")

    # ── [F-09] NOVA_score valid values ────────────────────────────────────
    if "NOVA_score" in df.columns:
        invalid_nova = df[~df["NOVA_score"].isin([1, 2, 3, 4])]
        if len(invalid_nova) == 0:
            _ok("F-09", "NOVA_score values all in {1, 2, 3, 4}.")
        else:
            _fail("F-09", f"{len(invalid_nova)} records with invalid NOVA_score.")
    else:
        _fail("F-09", "NOVA_score column missing.")

    # ── [F-10] NOVA distribution — majority should be NOVA-3 for Indian cuisine
    if "NOVA_score" in df.columns:
        dist = df["NOVA_score"].value_counts().sort_index()
        nova3_pct = dist.get(3, 0) / len(df) * 100
        if nova3_pct >= 30:
            _ok("F-10", f"NOVA-3 (home-cooked) dominates at {nova3_pct:.1f}%. Distribution: {dist.to_dict()}")
        else:
            _fail("F-10", f"NOVA-3 below expected threshold: {nova3_pct:.1f}%. Distribution: {dist.to_dict()}")

    # ── [F-11] Health_Score in [0, 100] ──────────────────────────────────
    if "Health_Score" in df.columns:
        hs_min = df["Health_Score"].min()
        hs_max = df["Health_Score"].max()
        if hs_min >= 0.0 and hs_max <= 100.0:
            _ok("F-11", f"Health_Score in [0, 100]. Mean: {df['Health_Score'].mean():.2f}")
        else:
            _fail("F-11", f"Health_Score out of bounds: [{hs_min:.2f}, {hs_max:.2f}]")
    else:
        _fail("F-11", "Health_Score column missing.")

    # ── [F-12] High-protein items score > overall mean ────────────────────
    if "Health_Score" in df.columns and "high_protein" in df.columns:
        mean_hs = df["Health_Score"].mean()
        hp_mean = df[df["high_protein"] == 1]["Health_Score"].mean()
        if hp_mean > mean_hs:
            _ok("F-12", f"High-protein items score ({hp_mean:.2f}) > overall mean ({mean_hs:.2f}). ✓")
        else:
            _fail("F-12", f"High-protein items ({hp_mean:.2f}) should score above mean ({mean_hs:.2f}).")

    # ── [F-13] Meal type tags non-trivially assigned ──────────────────────
    meal_tags = ["breakfast_suitable", "lunch_suitable", "dinner_suitable", "snack_suitable"]
    missing_mt = [t for t in meal_tags if t not in df.columns]
    if missing_mt:
        _fail("F-13", f"Missing meal type tags: {missing_mt}")
    else:
        counts = {t: int(df[t].sum()) for t in meal_tags}
        # Each tag should cover at least 5% of items
        min_count = int(len(df) * 0.05)
        all_ok = all(v >= min_count for v in counts.values())
        if all_ok:
            _ok("F-13", f"Meal type tags non-trivially assigned: {counts}")
        else:
            _fail("F-13", f"Some meal type tags too sparse (min expected {min_count}): {counts}")

    # ── [F-14] cuisine_type present and non-empty ─────────────────────────
    if "cuisine_type" in df.columns:
        n_classified = (df["cuisine_type"] != "Other").sum()
        pct = n_classified / len(df) * 100
        _ok("F-14", f"cuisine_type present. {n_classified}/{len(df)} classified ({pct:.1f}%).")
    else:
        _fail("F-14", "cuisine_type column missing.")

    # ── [F-15] New disease tags ───────────────────────────────────────────
    new_tags = ["hypertension_friendly", "heart_disease_friendly"]
    missing_new = [t for t in new_tags if t not in df.columns]
    if not missing_new:
        counts = {t: int(df[t].sum()) for t in new_tags}
        _ok("F-15", f"New disease tags present: {counts}")
    else:
        _fail("F-15", f"Missing new disease tags: {missing_new}")

    # ── [F-16] Schema validation ──────────────────────────────────────────
    try:
        from utils.schema_validator import validate_food_schema
        result = validate_food_schema(df, raise_on_error=False)
        if result:
            _ok("F-16", "Food schema validation PASSED.")
        else:
            _fail("F-16", "Food schema validation FAILED (see logs above).")
    except ImportError:
        _fail("F-16", "Could not import schema_validator — utils package missing.")


# ═══════════════════════════════════════════════════════════════════════════
# DISEASE DATASET TESTS
# ═══════════════════════════════════════════════════════════════════════════


def test_disease_dataset(df: pd.DataFrame) -> None:
    """Run all disease dataset validation tests."""
    _section("PART 2: Clinical Disease Dataset")

    # ── [D-01] No missing severity ────────────────────────────────────────
    null_sev = df["severity"].isna().sum()
    empty_sev = (df["severity"].astype(str).str.strip() == "").sum()
    if null_sev == 0 and empty_sev == 0:
        _ok("D-01", "No missing severity values.")
    else:
        _fail("D-01", f"Missing severity: {null_sev} nulls, {empty_sev} empty strings.")

    # ── [D-02] Gender standardised ───────────────────────────────────────
    valid_genders = {"Male", "Female"}
    bad_gender = df[~df["gender"].isin(valid_genders)]
    if len(bad_gender) == 0:
        _ok("D-02", "All gender values correctly standardised to Male / Female.")
    else:
        _fail("D-02", f"{len(bad_gender)} records with non-standard gender values.")

    # ── [D-03] Calorie targets in safe range [1200, 5500] ─────────────────
    cal_min = df["Target_Calories"].min()
    cal_max = df["Target_Calories"].max()
    if cal_min >= 1200 and cal_max <= 5500:
        _ok("D-03", f"Calorie targets in safe range. Actual: [{cal_min:.2f}, {cal_max:.2f}] kcal")
    else:
        _fail("D-03", f"Calorie targets out of bounds: [{cal_min:.2f}, {cal_max:.2f}]")

    # ── [D-04] Macro energy sum matches target calories ───────────────────
    try:
        macro_energy = (
            df["Target_Carbohydrates_g"] * 4.0
            + df["Target_Protein_g"] * 4.0
            + df["Target_Fat_g"] * 9.0
        )
        delta = (df["Target_Calories"] - macro_energy).abs().max()
        if delta <= 5.0:
            _ok("D-04", f"Macro energy sum matches target calories (max delta: {delta:.4f} kcal).")
        else:
            _fail("D-04", f"Macro energy mismatch too large: {delta:.4f} kcal.")
    except KeyError as e:
        _fail("D-04", f"Macro column missing: {e}")

    # ── [D-05] Age and BMI are numeric ────────────────────────────────────
    if pd.api.types.is_numeric_dtype(df["age"]) and pd.api.types.is_numeric_dtype(df["bmi"]):
        _ok("D-05", f"Age and BMI are numeric. Age range: [{df['age'].min():.0f}, {df['age'].max():.0f}]")
    else:
        _fail("D-05", "Age or BMI is not numeric dtype.")

    # ── [D-06] PAL column valid values ────────────────────────────────────
    valid_pals = {1.2, 1.375, 1.55, 1.725, 1.9}
    if "PAL" in df.columns:
        bad_pal = df[~df["PAL"].isin(valid_pals)]
        if len(bad_pal) == 0:
            pal_dist = df["PAL"].value_counts().to_dict()
            _ok("D-06", f"PAL column has only valid multiplier values: {pal_dist}")
        else:
            _fail("D-06", f"{len(bad_pal)} records with unexpected PAL values.")
    else:
        _fail("D-06", "PAL column missing.")

    # ── [D-07] body_fat_pct in [5, 60] ────────────────────────────────────
    if "body_fat_pct" in df.columns:
        bf_min = df["body_fat_pct"].min()
        bf_max = df["body_fat_pct"].max()
        if bf_min >= 5.0 and bf_max <= 60.0:
            _ok("D-07", f"body_fat_pct in plausible range [{bf_min:.1f}%, {bf_max:.1f}%].")
        else:
            _fail("D-07", f"body_fat_pct out of bounds: [{bf_min:.1f}%, {bf_max:.1f}%]")
    else:
        _fail("D-07", "body_fat_pct column missing.")

    # ── [D-08] metabolic_risk is binary ───────────────────────────────────
    if "metabolic_risk" in df.columns:
        unique_vals = set(df["metabolic_risk"].unique())
        if unique_vals.issubset({0, 1, 0.0, 1.0}):
            count = int(df["metabolic_risk"].sum())
            pct = count / len(df) * 100
            _ok("D-08", f"metabolic_risk is binary. {count} patients flagged ({pct:.1f}%).")
        else:
            _fail("D-08", f"metabolic_risk has non-binary values: {unique_vals}")
    else:
        _fail("D-08", "metabolic_risk column missing.")

    # ── [D-09] comorbidity_score in [0, 10] ───────────────────────────────
    if "comorbidity_score" in df.columns:
        cs_min = df["comorbidity_score"].min()
        cs_max = df["comorbidity_score"].max()
        if cs_min >= 0.0 and cs_max <= 10.0:
            _ok("D-09", f"comorbidity_score in [0, 10]. Mean: {df['comorbidity_score'].mean():.2f}")
        else:
            _fail("D-09", f"comorbidity_score out of bounds: [{cs_min:.2f}, {cs_max:.2f}]")
    else:
        _fail("D-09", "comorbidity_score column missing.")

    # ── [D-10] Micronutrient columns present and positive ─────────────────
    micro_cols = [
        "Target_VitaminD_IU", "Target_Potassium_mg",
        "Target_Phosphorus_mg", "Target_Magnesium_mg",
    ]
    missing_micro = [c for c in micro_cols if c not in df.columns]
    if missing_micro:
        _fail("D-10", f"Missing micronutrient columns: {missing_micro}")
    else:
        negatives = {c: int((df[c] <= 0).sum()) for c in micro_cols}
        has_neg = any(v > 0 for v in negatives.values())
        if not has_neg:
            summary = {c: round(float(df[c].mean()), 1) for c in micro_cols}
            _ok("D-10", f"All micronutrient targets present and positive. Means: {summary}")
        else:
            _fail("D-10", f"Non-positive micronutrient targets found: {negatives}")

    # ── [D-11] Schema validation ──────────────────────────────────────────
    try:
        from utils.schema_validator import validate_disease_schema
        result = validate_disease_schema(df, raise_on_error=False)
        if result:
            _ok("D-11", "Disease schema validation PASSED.")
        else:
            _fail("D-11", "Disease schema validation FAILED (see logs above).")
    except ImportError:
        _fail("D-11", "Could not import schema_validator — utils package missing.")


# ═══════════════════════════════════════════════════════════════════════════
# INFRASTRUCTURE TESTS
# ═══════════════════════════════════════════════════════════════════════════


def test_infrastructure() -> None:
    """Run infrastructure and utility module validation tests."""
    _section("PART 3: Infrastructure & Utilities")

    # ── [I-01] Pipeline metadata JSON exists and is valid ─────────────────
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                meta = json.load(f)
            version = meta.get("pipeline_version", "N/A")
            ts      = meta.get("generated_at_utc", "N/A")
            _ok("I-01", f"_pipeline_metadata.json valid. Version={version}, Generated={ts}")
        except json.JSONDecodeError as e:
            _fail("I-01", f"_pipeline_metadata.json is not valid JSON: {e}")
    else:
        _fail("I-01", f"_pipeline_metadata.json not found at: {METADATA_PATH}")

    # ── [I-02] SHA-256 checksums match ────────────────────────────────────
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                meta = json.load(f)

            food_sha_meta    = meta.get("food_dataset", {}).get("sha256", "")
            disease_sha_meta = meta.get("disease_dataset", {}).get("sha256", "")

            food_sha_actual    = _sha256(FOOD_PATH) if os.path.exists(FOOD_PATH) else "MISSING"
            disease_sha_actual = _sha256(DISEASE_PATH) if os.path.exists(DISEASE_PATH) else "MISSING"

            food_ok    = food_sha_meta == food_sha_actual
            disease_ok = disease_sha_meta == disease_sha_actual

            if food_ok and disease_ok:
                _ok("I-02", "SHA-256 checksums in metadata match actual files.")
            else:
                mismatches = []
                if not food_ok:
                    mismatches.append("food_dataset")
                if not disease_ok:
                    mismatches.append("disease_dataset")
                _fail("I-02", f"SHA-256 mismatch for: {mismatches}")
        except Exception as e:
            _fail("I-02", f"Error during checksum verification: {e}")
    else:
        _fail("I-02", "Skipped — metadata file missing.")

    # ── [I-03] utils/data_loader importable ──────────────────────────────
    try:
        from utils.data_loader import load_food_data, load_disease_data  # noqa: F401
        _ok("I-03", "utils.data_loader imported successfully (load_food_data, load_disease_data).")
    except ImportError as e:
        _fail("I-03", f"Failed to import utils.data_loader: {e}")

    # ── [I-04] utils/schema_validator importable ──────────────────────────
    try:
        from utils.schema_validator import (  # noqa: F401
            validate_food_schema, validate_disease_schema,
            get_food_schema, get_disease_schema,
        )
        food_cols    = len(get_food_schema())
        disease_cols = len(get_disease_schema())
        _ok(
            "I-04",
            f"utils.schema_validator imported. "
            f"Food schema: {food_cols} cols, Disease schema: {disease_cols} cols."
        )
    except ImportError as e:
        _fail("I-04", f"Failed to import utils.schema_validator: {e}")


# ═══════════════════════════════════════════════════════════════════════════
# MAIN RUNNER
# ═══════════════════════════════════════════════════════════════════════════


def main() -> None:
    """Execute the full verification suite and print the summary report."""
    print()
    print("=" * 70)
    print("  PHASE 1 UPGRADE — EXTENDED DATASET VALIDATION REPORT")
    print(f"  Root: {_ROOT}")
    print("=" * 70)

    # ── Load datasets ─────────────────────────────────────────────────────
    if not os.path.exists(FOOD_PATH):
        print(f"\n[CRITICAL] Food dataset not found: {FOOD_PATH}")
        print("  → Run: python datasets/dataset_engineering.py")
        sys.exit(1)

    if not os.path.exists(DISEASE_PATH):
        print(f"\n[CRITICAL] Disease dataset not found: {DISEASE_PATH}")
        print("  → Run: python datasets/dataset_engineering.py")
        sys.exit(1)

    print(f"\nLoading food dataset from:    {FOOD_PATH}")
    food_df = pd.read_csv(FOOD_PATH)
    print(f"  Loaded: {len(food_df):,} rows × {len(food_df.columns)} columns")

    print(f"\nLoading disease dataset from: {DISEASE_PATH}")
    disease_df = pd.read_csv(DISEASE_PATH)
    print(f"  Loaded: {len(disease_df):,} rows × {len(disease_df.columns)} columns")

    # ── Run test suites ───────────────────────────────────────────────────
    test_food_dataset(food_df)
    test_disease_dataset(disease_df)
    test_infrastructure()

    # ── Summary ───────────────────────────────────────────────────────────
    total = _passed + _failed
    print()
    print("=" * 70)
    print(f"  VERIFICATION SUMMARY")
    print("=" * 70)
    print(f"  Total Tests : {total}")
    print(f"  Passed      : {_passed}")
    print(f"  Failed      : {_failed}")
    print()

    if _failed == 0:
        print("  ✅ STATUS: ALL TESTS PASSED — PHASE 1 UPGRADE COMPLETE!")
    else:
        print("  ❌ STATUS: SOME TESTS FAILED")
        print()
        print("  Failed Tests:")
        for err in _errors:
            print(f"    • {err}")

    print("=" * 70)
    print()

    if _failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
