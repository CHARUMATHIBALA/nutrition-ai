"""
Dashboard data aggregation for HealthMate.
"""
from meal_plan_service import calculate_daily_calories
from datetime import datetime, timedelta

QUICK_TIPS = [
    {"icon": "droplet", "text": "Drink 8 glasses of water daily"},
    {"icon": "walk", "text": "Take a 10-minute walk after meals"},
    {"icon": "moon", "text": "Get 7-8 hours of sleep"},
    {"icon": "apple", "text": "Include fiber-rich foods in every meal"},
]


def calculate_profile_completion(user) -> int:
    """Calculate profile completion percentage."""
    required_fields = [
        'name', 'email', 'age', 'gender', 'height', 'weight',
        'activity_level', 'goal_type', 'disease'
    ]
    completed = 0
    for field in required_fields:
        if hasattr(user, field) and getattr(user, field):
            completed += 1
    return int((completed / len(required_fields)) * 100)


def get_weight_history_data(user) -> dict:
    """Get weight history data for graph."""
    # This would typically come from database
    # For now, return sample data based on user's current weight
    current_weight = getattr(user, 'weight', 70)
    target_weight = current_weight - getattr(user, 'target_weight_loss', 5)
    
    # Generate sample weekly data
    weights = []
    dates = []
    for i in range(7):
        date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
        # Simulate gradual weight loss
        weight = current_weight - (i * 0.3) if i < 6 else current_weight
        weights.append(round(weight, 1))
        dates.append(date)
    
    return {
        'current': current_weight,
        'target': target_weight,
        'history': weights,
        'dates': dates
    }


def get_calories_consumed(user) -> dict:
    """Get today's calories consumed data."""
    # This would typically come from meal completion tracking
    # For now, return sample data
    daily_target = calculate_daily_calories(
        user.weight, user.height, user.age, user.gender,
        user.activity_level, user.goal_type,
    )
    
    # Simulate partial completion
    consumed = int(daily_target * 0.6)
    
    return {
        'consumed': consumed,
        'target': daily_target,
        'remaining': daily_target - consumed,
        'percentage': int((consumed / daily_target) * 100)
    }


def get_dashboard_data(user) -> dict:
    """Build dashboard payload from user model."""
    disease = getattr(user, "disease", None) or "diabetes"
    severity = getattr(user, "disease_severity", None) or "moderate"
    goal_type = getattr(user, "goal_type", None) or "weight_loss"
    target_loss = getattr(user, "target_weight_loss", None) or 5

    daily_cals = calculate_daily_calories(
        user.weight, user.height, user.age, user.gender,
        user.activity_level, goal_type,
    )

    bmi = user.bmi or 24.0
    bmi_label = "Normal"
    if bmi < 18.5:
        bmi_label = "Underweight"
    elif bmi >= 25:
        bmi_label = "Overweight" if bmi < 30 else "Obese"

    goal_label = "Weight Loss" if "loss" in (goal_type or "").lower() else goal_type or "Maintain Health"
    
    # Calculate target weight
    current_weight = getattr(user, 'weight', 70)
    target_weight = current_weight - target_loss

    return {
        "greeting": user.name or "User",
        "user_profile": {
            "name": user.name or "User",
            "email": getattr(user, 'email', ''),
            "age": getattr(user, 'age', 28),
            "gender": getattr(user, 'gender', 'Female'),
            "height": getattr(user, 'height', 165),
            "weight": current_weight,
            "target_weight": target_weight,
            "activity_level": getattr(user, 'activity_level', 'Moderate'),
            "food_preference": getattr(user, 'food_preference', 'Indian'),
            "region": getattr(user, 'region', 'North India'),
        },
        "metrics": {
            "bmi": {"value": round(bmi, 1), "label": bmi_label},
            "weight": {"value": current_weight, "unit": "kg", "updated": "today"},
            "target_weight": {"value": target_weight, "unit": "kg"},
            "goal": {"type": goal_label, "target": f"-{target_loss} kg target"},
            "calories": {"value": daily_cals, "unit": "kcal", "label": "Recommended"},
        },
        "health_overview": {
            "disease": disease.replace("_", " ").title(),
            "severity": severity.title(),
            "goal": "Lose Weight" if goal_label and "loss" in goal_label.lower() else goal_label,
            "daily_target": f"{daily_cals} kcal",
        },
        "today_meal": {
            "diet_type": "Low GI, Balanced Diet" if "diabet" in disease.lower() else "Balanced Diet",
            "progress": "3/5 meals completed",
            "completed_count": 3,
            "total_count": 5,
        },
        "today_exercise": {
            "name": "Brisk Walking",
            "duration": "30 minutes",
            "completed": False,
        },
        "weekly_progress": {
            "meals_completed": 18,
            "meals_total": 35,
            "exercises_completed": 4,
            "exercises_total": 7,
            "weight_loss": round(current_weight - (current_weight - 0.5), 1),
        },
        "weight_history": get_weight_history_data(user),
        "calories_consumed": get_calories_consumed(user),
        "profile_completion": calculate_profile_completion(user),
        "quick_tips": QUICK_TIPS,
        "progress_percent": 60,
        "daily_calories": daily_cals,
        "disease": disease,
        "severity": severity,
        "goal_type": goal_type,
    }
