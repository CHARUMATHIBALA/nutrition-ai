"""
7-day meal plan generator using the hybrid recommendation system.
"""
import random
import logging
import time
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

def _log_step(step: str, started_at: Optional[float] = None) -> float:
    now = time.time()
    if started_at is None:
        logger.info("[%s] meal_plan_service: %s", datetime.now().isoformat(timespec="milliseconds"), step)
    else:
        logger.info(
            "[%s] meal_plan_service: %s (%.2fs)",
            datetime.now().isoformat(timespec="milliseconds"),
            step,
            now - started_at,
        )
    return now

MEAL_SLOTS = [
    {"key": "breakfast", "label": "Breakfast", "ratio": 0.25},
    {"key": "morning_snack", "label": "Morning Snack", "ratio": 0.10},
    {"key": "lunch", "label": "Lunch", "ratio": 0.30},
    {"key": "evening_snack", "label": "Evening Snack", "ratio": 0.10},
    {"key": "dinner", "label": "Dinner", "ratio": 0.25},
]

MEAL_TAGS = {
    "breakfast": ["Low GI", "High Fiber"],
    "morning_snack": ["Probiotic", "Light"],
    "lunch": ["Balanced", "High Protein"],
    "evening_snack": ["Low Calorie", "Nutrient Dense"],
    "dinner": ["Light", "Easy Digest"],
}

FOOD_IMAGES = {
    "oats": "https://images.unsplash.com/photo-1517673400267-025144a0d500?w=400&h=300&fit=crop",
    "dal": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400&h=300&fit=crop",
    "roti": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&h=300&fit=crop",
    "salad": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400&h=300&fit=crop",
    "rice": "https://images.unsplash.com/photo-1536304993881-ff6e9eefa2a6?w=400&h=300&fit=crop",
    "default": "https://images.unsplash.com/photo-1490645935967-10de6ba17061?w=400&h=300&fit=crop",
}


def calculate_daily_calories(weight_kg, height_cm, age, gender, activity_level, goal_type="weight_loss"):
    """Estimate daily calorie target."""
    if gender and gender.lower() in ("male", "m"):
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

    multipliers = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very active": 1.9,
    }
    level = (activity_level or "moderate").lower()
    multiplier = multipliers.get(level, 1.55)
    tdee = bmr * multiplier

    if goal_type and "loss" in goal_type.lower():
        return max(1200, int(tdee - 500))
    if goal_type and "gain" in goal_type.lower():
        return int(tdee + 300)
    return int(tdee)


def _food_image(name: str) -> str:
    lower = name.lower()
    for key, url in FOOD_IMAGES.items():
        if key in lower:
            return url
    return FOOD_IMAGES["default"]


def _extract_calories(food_row, nutrients: dict) -> int:
    # Check nutrients dict first
    for key in nutrients:
        if "calor" in key.lower():
            return max(50, int(float(nutrients[key])))
    # Check food row columns explicitly first
    if hasattr(food_row, "index"):
        if "Calories (kcal)" in food_row.index:
            val = food_row["Calories (kcal)"]
            if val and str(val) != "nan":
                return max(50, int(float(val)))
        for col in food_row.index:
            if "calor" in str(col).lower():
                val = food_row[col]
                if val and str(val) != "nan":
                    return max(50, int(float(val)))
    return random.randint(180, 400)


def _build_tags(disease: str, meal_key: str) -> List[str]:
    base = MEAL_TAGS.get(meal_key, ["Healthy"])
    if disease and "diabet" in disease.lower():
        return ["Low GI"] + base[:1]
    return base[:2]


def generate_meal_plan(
    recommender,
    disease: str = "diabetes",
    severity: str = "moderate",
    daily_calories: int = 1650,
    user_id: Optional[int] = None,
    food_preference: Optional[str] = None,
    region: Optional[str] = None,
    goal: Optional[str] = None,
) -> Dict:
    """Generate a 7-day meal plan from hybrid recommendations."""
    t0 = _log_step(
        f"generate_meal_plan() start disease={disease}, severity={severity}, "
        f"calories={daily_calories}, user_id={user_id}, goal={goal}"
    )
    metadata = {"severity": severity}
    
    t1 = _log_step("Before recommender.recommend()")
    try:
        foods_df, metadata = recommender.recommend(
            disease=disease,
            severity=severity,
            top_n=40,
            user_id=user_id,
            goal=goal,
        )
        _log_step(f"After recommender.recommend() returned {len(foods_df)} foods", t1)
    except Exception as e:
        logger.error("Recommender failed: %s", e)
        foods_df = None

    name_col = None
    if foods_df is not None and len(foods_df) > 0:
        # First check for exact known column name
        if "Dish Name" in foods_df.columns:
            name_col = "Dish Name"
        else:
            logger.info(f"Checking food dataframe columns: {foods_df.columns.tolist()}")
            for col in foods_df.columns:
                logger.info(f"Checking column: {col} (lower: {col.lower()})")
                if any(k in col.lower() for k in ["name", "dish", "food"]):
                    name_col = col
                    logger.info(f"Found name column: {name_col}")
                    break
        if name_col is None:
            logger.warning("No name column found, using first column")
            name_col = foods_df.columns[0]

    food_list = []
    if foods_df is not None and len(foods_df) > 0:
        for _, row in foods_df.iterrows():
            nutrients = {}
            for col in foods_df.columns:
                if any(n in col.lower() for n in ["calor", "protein", "carb", "fiber", "sugar"]):
                    val = row[col]
                    if val is not None and str(val) != "nan":
                        nutrients[col] = float(val)
            food_list.append({
                "name": str(row[name_col]),
                "calories": _extract_calories(row, nutrients),
                "nutrients": nutrients,
                "score": float(row.get("hybrid_score", row.get("nutrition_score", 0.8))),
            })
        logger.info(f"Extracted {len(food_list)} foods from recommender")
    else:
        logger.warning("Using fallback food list")
        food_list = [
            {"name": "Oats with Nuts", "calories": 350, "nutrients": {}, "score": 0.9},
            {"name": "Greek Yogurt", "calories": 120, "nutrients": {}, "score": 0.85},
            {"name": "Dal with Brown Rice", "calories": 420, "nutrients": {}, "score": 0.88},
            {"name": "Roasted Chana", "calories": 150, "nutrients": {}, "score": 0.82},
            {"name": "Grilled Paneer Salad", "calories": 280, "nutrients": {}, "score": 0.87},
            {"name": "Vegetable Upma", "calories": 310, "nutrients": {}, "score": 0.84},
            {"name": "Moong Dal Khichdi", "calories": 380, "nutrients": {}, "score": 0.86},
            {"name": "Fruit Bowl", "calories": 130, "nutrients": {}, "score": 0.8},
        ]

    if len(food_list) < 35:
        extras = [
            {"name": "Oats with Nuts", "calories": 350, "nutrients": {}, "score": 0.9},
            {"name": "Greek Yogurt", "calories": 120, "nutrients": {}, "score": 0.85},
            {"name": "Dal with Brown Rice", "calories": 420, "nutrients": {}, "score": 0.88},
            {"name": "Roasted Chana", "calories": 150, "nutrients": {}, "score": 0.82},
            {"name": "Grilled Paneer Salad", "calories": 280, "nutrients": {}, "score": 0.87},
            {"name": "Vegetable Upma", "calories": 310, "nutrients": {}, "score": 0.84},
            {"name": "Moong Dal Khichdi", "calories": 380, "nutrients": {}, "score": 0.86},
            {"name": "Fruit Bowl", "calories": 130, "nutrients": {}, "score": 0.8},
        ]
        food_list.extend(extras)

    # Shuffle with seed for variety across days
    rng = random.Random(hash(f"{disease}-{severity}-{user_id or 0}"))
    pool = food_list.copy()
    rng.shuffle(pool)

    days = []
    idx = 0
    for day_num in range(1, 8):
        meals = []
        day_total = 0
        for slot in MEAL_SLOTS:
            food = pool[idx % len(pool)]
            idx += 1
            target_cals = int(daily_calories * slot["ratio"])
            meals.append({
                "type": slot["key"],
                "label": slot["label"],
                "name": food["name"],
                "calories": food["calories"],
                "target_calories": target_cals,
                "tags": _build_tags(disease, slot["key"]),
                "image": _food_image(food["name"]),
                "completed": False,
            })
            day_total += food["calories"]

        days.append({
            "day": day_num,
            "label": f"Day {day_num}",
            "meals": meals,
            "total_calories": day_total,
            "target_calories": daily_calories,
            "calorie_percent": min(100, int(day_total / daily_calories * 100)),
        })

    # Calculate macro targets based on goal
    macro_targets = None
    if hasattr(recommender, 'rule_based') and hasattr(recommender.rule_based, 'get_macro_targets'):
        macro_targets = recommender.rule_based.get_macro_targets(daily_calories, goal)
    
    _log_step("generate_meal_plan() returning plan", t0)
    return {
        "disease": disease,
        "severity": metadata.get("severity", severity) if foods_df is not None else severity,
        "daily_calories": daily_calories,
        "days": days,
        "diet_type": "Low GI, Balanced Diet" if "diabet" in disease.lower() else "Balanced Diet",
        "benefit_note": (
            "This plan is designed to help manage blood sugar levels, support weight loss, "
            "and improve overall metabolic health."
        ),
        "goal": goal,
        "macro_targets": macro_targets,
    }
