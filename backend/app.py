import sys
import os
# Add the backend directory to path to ensure local_db, models, etc are found
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, session
from flask_cors import CORS
import pandas as pd
import numpy as np
import sqlite3
import json
import logging
import threading
import time
from collections import defaultdict
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Remove top-level import of HybridRecommendationSystem for faster startup
# import only when needed inside get_recommender()
from recommendation.optimizer import SimulatedAnnealingOptimizer
from local_db import init_db, calculate_bmi
from models import User, UserProfile, WeightHistory, HealthGoal, Exercise
from database.db import get_db_session, ActivityLog, Disease
from feedback import get_rl_recommender
from exercise_recommender import get_exercise_recommender
from meal_plan_service import generate_meal_plan, calculate_daily_calories
from dashboard_service import get_dashboard_data

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'  # Change this in production
CORS(app, supports_credentials=True, origins=['http://localhost:5173', 'http://127.0.0.1:5173', 'http://localhost:5174', 'http://127.0.0.1:5174', '*'])

# Initialize database
init_db()

# Initialize recommenders
hybrid_recommender = None
rl_recommender = None
exercise_recommender_instance = None
_recommender_lock = threading.Lock()

def _log_step(step: str, started_at: Optional[float] = None) -> float:
    """Emit a timestamped log line; return a new timer origin."""
    now = time.time()
    if started_at is None:
        logger.info("[%s] %s", datetime.now().isoformat(timespec="milliseconds"), step)
    else:
        logger.info(
            "[%s] %s (%.2fs)",
            datetime.now().isoformat(timespec="milliseconds"),
            step,
            now - started_at,
        )
    return now

def get_recommender():
    """Lazy load the hybrid recommendation system (singleton, thread-safe)."""
    global hybrid_recommender
    if hybrid_recommender is not None:
        return hybrid_recommender

    with _recommender_lock:
        if hybrid_recommender is None:
            t0 = _log_step("get_recommender(): initializing HybridRecommendationSystem")
            from recommendation.recommendation import HybridRecommendationSystem
            csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'datasets/cleaned_dataset.csv')
            hybrid_recommender = HybridRecommendationSystem(csv_path)
            _log_step("get_recommender(): initialization complete", t0)
    return hybrid_recommender

def get_rl():
    """Lazy load Q-Learning recommendation system"""
    global rl_recommender
    if rl_recommender is None:
        rl_recommender = get_rl_recommender()
    return rl_recommender

def get_exercise_rec():
    """Lazy load exercise recommendation system"""
    global exercise_recommender_instance
    if exercise_recommender_instance is None:
        exercise_recommender_instance = get_exercise_recommender()
        exercise_recommender_instance.initialize_database()
    return exercise_recommender_instance

@app.route('/')
def home():
    """Home page - redirect to React frontend or show welcome message"""
    return jsonify({
        "success": True,
        "message": "Welcome to the Nutrition Recommendation System API! Please use the React frontend at http://localhost:5173/",
        "endpoints": {
            "register": "/api/register",
            "user": "/api/user",
            "dashboard": "/api/dashboard",
            "meal_plan": "/api/meal-plan",
            "weekly_exercise": "/api/weekly-exercise"
        }
    })

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """API endpoint for hybrid food recommendations"""
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        data = request.json
        disease = data.get('disease', 'diabetes')
        severity = data.get('severity', None)  # Allow None for auto-classification
        goal = data.get('goal', None)  # Health goal for personalization
        top_n = data.get('top_n', 10)
        
        logger.info(f"Recommendation API called: disease={disease}, severity={severity}, goal={goal}, top_n={top_n}")
        
        # Extract optional parameters for hybrid system
        liked_foods = data.get('liked_foods', [])
        user_id = data.get('user_id')
        
        # Extract hybrid weights (default if not provided)
        rule_weight = data.get('rule_weight', 0.5)
        content_weight = data.get('content_weight', 0.3)
        collab_weight = data.get('collab_weight', 0.2)
        
        # Extract medical markers if provided
        markers = {}
        if data.get('hba1c'):
            markers['hba1c'] = float(data['hba1c'])
        if data.get('systolic'):
            markers['systolic'] = float(data['systolic'])
        if data.get('diastolic'):
            markers['diastolic'] = float(data['diastolic'])
        if data.get('egfr'):
            markers['egfr'] = float(data['egfr'])
        if data.get('risk_score'):
            markers['risk_score'] = float(data['risk_score'])
        if data.get('bmi'):
            markers['bmi'] = float(data['bmi'])
        
        logger.info(f"Markers: {markers}")
        logger.info(f"Liked foods: {liked_foods}")
        logger.info(f"Weights - Rule: {rule_weight}, Content: {content_weight}, Collab: {collab_weight}")
        
        rec = get_recommender()
        foods, metadata = rec.recommend(
            disease=disease,
            severity=severity,
            top_n=top_n,
            liked_foods=liked_foods,
            user_id=user_id,
            rule_weight=rule_weight,
            content_weight=content_weight,
            collab_weight=collab_weight,
            goal=goal,
            **markers
        )
        
        logger.info(f"Recommendation generated successfully. Returning {len(foods)} foods")
        
        # Convert to JSON-friendly format
        results = []
        name_col = None
        for col in foods.columns:
            if any(keyword in col.lower() for keyword in ['name', 'dish', 'food', 'item']):
                name_col = col
                break
        
        if name_col is None:
            name_col = foods.columns[0]
        
        for idx, row in foods.head(top_n).iterrows():
            result = {
                'name': row[name_col],
                'score': float(row['nutrition_score']),
                'recommendation_score': float(row['recommendation_score']),
                'health_score': float(row['health_score']),
                'nutrition_score': float(row['overall_nutrition_score']),
                'content_score': float(row['content_score']),
                'collab_score': float(row['collab_score']),
                'hybrid_score': float(row['hybrid_score']),
                'component_scores': row['component_scores'],
                'nutrients': {}
            }
            
            # Add key nutrients
            nutrient_cols = [col for col in foods.columns 
                           if any(nut in col.lower() for nut in 
                                  ['calories', 'protein', 'carbs', 'fat', 'fiber', 
                                   'sugar', 'sodium', 'potassium'])]
            
            for col in nutrient_cols[:5]:
                val = row[col]
                if pd.notna(val):
                    result['nutrients'][col] = float(val)
            
            results.append(result)
        
        logger.info(f"Converted {len(results)} foods to JSON format")
        
        return jsonify({
            'success': True,
            'disease': disease,
            'severity': metadata['severity'],
            'goal': metadata.get('goal'),
            'metadata': metadata,
            'recommendations': results
        })
        
    except Exception as e:
        import traceback
        logger.error(f"Recommendation API error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/feedback', methods=['POST'])
def feedback():
    """API endpoint to accept user feedback and update RL model"""
    try:
        data = request.json
        accepted = bool(data.get('accepted', True))
        
        # Get next state parameters (default to current values if not provided)
        next_disease = data.get('next_disease', 'none')
        next_severity = data.get('next_severity', 'normal')
        next_region = data.get('next_region', 'central')
        next_meal_time = data.get('next_meal_time', 'lunch')
        
        # Get RL recommender
        rl = get_rl()
        
        # Process feedback
        rl.give_feedback(
            accepted=accepted,
            next_disease=next_disease,
            next_severity=next_severity,
            next_region=next_region,
            next_meal_time=next_meal_time
        )
        
        return jsonify({
            'success': True,
            'message': 'Feedback processed successfully!'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/diseases', methods=['GET'])
def get_diseases():
    """Get available diseases"""
    rec = get_recommender()
    diseases = rec.get_available_diseases()
    return jsonify({
        'diseases': diseases,
        'severities': ['normal', 'mild', 'moderate', 'severe']
    })

@app.route('/api/weights', methods=['GET'])
def get_weights():
    """Get nutrient weights for a disease and severity"""
    disease = request.args.get('disease', 'diabetes')
    severity = request.args.get('severity', 'moderate')
    
    try:
        rec = get_recommender()
        weights = rec.get_nutrient_weights(disease, severity)
        
        return jsonify({
            'success': True,
            'disease': disease,
            'severity': severity,
            'weights': weights
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/marker-info', methods=['GET'])
def get_marker_info():
    """Get marker information for a disease"""
    disease = request.args.get('disease', 'diabetes')
    
    try:
        rec = get_recommender()
        marker_info = rec.get_marker_info(disease)
        
        return jsonify({
            'success': True,
            'disease': disease,
            'marker_info': marker_info
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/register', methods=['POST'])
def api_register():
    """JSON API for user registration / onboarding"""
    try:
        data = request.json or {}
        print("Received data:", data)
        
        # Helper to get value or default, handling empty strings
        def get_or_default(key, default, type_fn=None):
            val = data.get(key)
            if val in (None, ''):
                return default
            if type_fn:
                return type_fn(val)
            return val
        
        email = get_or_default('email', 'user@example.com')
        # Check if email already exists
        existing_user = User.get_by_email(email)
        if existing_user:
            return jsonify({'success': False, 'error': 'This email is already registered. Please use a different email or log in.'}), 400
        
        height = get_or_default('height', 170.0, float)
        weight = get_or_default('weight', 65.0, float)
        user = User(
            name=get_or_default('name', 'Anonymous'),
            age=get_or_default('age', 25, int),
            gender=get_or_default('gender', 'Female'),
            height=height,
            weight=weight,
            bmi=calculate_bmi(height, weight),
            region=get_or_default('region', get_or_default('cuisine_preference', 'South Indian')),
            food_preference=get_or_default('food_preference', 'Vegetarian'),
            activity_level=get_or_default('activity_level', 'Moderate'),
            meal_timing=get_or_default('meal_timing', 'Regular'),
            allergies=get_or_default('allergies', ''),
            budget=get_or_default('budget', 'Medium'),
            email=email,
            disease=get_or_default('disease', 'none'),
            disease_severity=get_or_default('disease_severity', 'none'),
            medical_conditions=get_or_default('medical_conditions', ''),
            sleep_hours=get_or_default('sleep_hours', '7-8'),
            goal_type=get_or_default('goal_type', 'weight_loss'),
            target_weight_loss=get_or_default('target_weight_loss', 5.0, float),
            cuisine_preference=get_or_default('cuisine_preference', 'South Indian'),
            profile_complete=1,
            # New health fields
            phone_number=get_or_default('phone_number', ''),
            disease_duration=get_or_default('disease_duration', ''),
            smoking_status=get_or_default('smoking_status', 'Non-smoker'),
            alcohol_consumption=get_or_default('alcohol_consumption', 'None'),
            state=get_or_default('state', ''),
            city=get_or_default('city', ''),
            allergy_milk=get_or_default('allergy_milk', False, bool),
            allergy_nuts=get_or_default('allergy_nuts', False, bool),
            allergy_seafood=get_or_default('allergy_seafood', False, bool),
            allergy_egg=get_or_default('allergy_egg', False, bool),
            allergy_gluten=get_or_default('allergy_gluten', False, bool),
            goal_weight_loss=get_or_default('goal_weight_loss', False, bool),
            goal_weight_gain=get_or_default('goal_weight_gain', False, bool),
            goal_maintain_weight=get_or_default('goal_maintain_weight', False, bool),
            goal_muscle_gain=get_or_default('goal_muscle_gain', False, bool),
            goal_reduce_sugar=get_or_default('goal_reduce_sugar', False, bool),
            goal_reduce_cholesterol=get_or_default('goal_reduce_cholesterol', False, bool),
            goal_improve_kidney_health=get_or_default('goal_improve_kidney_health', False, bool),
        )
        saved = user.save()
        session['user_id'] = saved.id
        WeightHistory(user_id=saved.id, weight=weight, bmi=saved.bmi).save()
        return jsonify({'success': True, 'user': saved.to_dict()})
    except Exception as e:
        import traceback
        print("Full traceback:", traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/login', methods=['POST'])
def api_login():
    """JSON API for user login"""
    try:
        data = request.json or {}
        email = data.get('email')
        
        if not email:
            return jsonify({'success': False, 'error': 'Email is required'}), 400
        
        # Find user by email
        user = User.get_by_email(email)
        if not user:
            return jsonify({'success': False, 'error': 'User not found. Please register first.'}), 404
        
        # Set session
        session['user_id'] = user.id
        
        return jsonify({'success': True, 'user': user.to_dict()})
    except Exception as e:
        import traceback
        print("Full traceback:", traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/logout', methods=['POST'])
def api_logout():
    """JSON API for user logout"""
    try:
        session.pop('user_id', None)
        return jsonify({'success': True, 'message': 'Logged out successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/dashboard', methods=['GET'])
def api_dashboard():
    """Dashboard data for logged-in user"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    return jsonify({'success': True, 'dashboard': get_dashboard_data(user), 'user': user.to_dict()})


@app.route('/api/meal-plan', methods=['GET'])
def api_meal_plan():
    """7-day personalized meal plan"""
    t0 = _log_step("Entering /api/meal-plan")

    t1 = _log_step("Before session lookup")
    user_id = session.get('user_id')
    _log_step(f"After session lookup (user_id={user_id})", t1)

    t2 = _log_step("Before User.get_by_id()")
    user = User.get_by_id(user_id) if user_id else None
    _log_step(f"After User.get_by_id() (found={user is not None})", t2)

    disease = request.args.get('disease') or (user.disease if user else 'diabetes')
    severity = request.args.get('severity') or (user.disease_severity if user else 'moderate')
    goal = request.args.get('goal') or (user.goal_type if user else None)

    allowed_diseases = ['diabetes', 'obesity', 'kidney', 'hypertension', 'heart_disease']
    if not disease or disease.lower() == 'none' or disease.lower() not in allowed_diseases:
        disease = 'diabetes'
        severity = 'mild'

    daily_cals = calculate_daily_calories(
        user.weight if user else 62,
        user.height if user else 165,
        user.age if user else 28,
        user.gender if user else 'Female',
        user.activity_level if user else 'Moderate',
        user.goal_type if user else 'weight_loss',
    )

    try:
        t3 = _log_step("Before get_recommender()")
        rec = get_recommender()
        _log_step("After get_recommender()", t3)

        t4 = _log_step("Before generate_meal_plan()")
        plan = generate_meal_plan(
            rec, disease=disease, severity=severity,
            daily_calories=daily_cals, user_id=user_id,
            food_preference=user.food_preference if user else None,
            region=user.region if user else None,
            goal=goal,
        )
        _log_step("After generate_meal_plan()", t4)

        t5 = _log_step("Before jsonify()")
        response = jsonify({'success': True, 'plan': plan})
        _log_step("After jsonify()", t5)
        _log_step("Leaving /api/meal-plan (success)", t0)
        return response
    except Exception as e:
        import traceback
        logger.error("ERROR in /api/meal-plan: %s", e)
        logger.error(traceback.format_exc())
        _log_step(f"Leaving /api/meal-plan (error after {time.time() - t0:.2f}s)", t0)
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/weekly-exercise', methods=['GET'])
def api_weekly_exercise():
    """Weekly exercise plan for user"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404

    disease = (user.disease or 'diabetes').lower()
    severity = (user.disease_severity or 'moderate').lower()
    ex_rec = get_exercise_rec()
    exercises = ex_rec.recommend_exercises(disease, severity, user_id)

    weekly_types = ['Brisk Walking', 'Cycling', 'Yoga', 'Strength Training',
                    'Brisk Walking', 'Swimming', 'Rest / Light Stretching']
    weekly_durations = ['30 min', '25 min', '40 min', '30 min', '30 min', '35 min', '15 min']

    with get_db_session() as db_session:
        completed_days = {
            log.day_number for log in db_session.query(ActivityLog)
            .filter_by(user_id=user_id, activity_type='exercise').all()
        }

    today_ex = exercises[0].to_dict() if exercises else {
        'exercise_name': 'Brisk Walking', 'duration': '30 min',
        'calories_burned_per_session': 180,
        'precautions': 'Monitor blood sugar. Stay hydrated.',
    }

    week_plan = []
    for i in range(7):
        week_plan.append({
            'day': i + 1,
            'label': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][i],
            'exercise': weekly_types[i],
            'duration': weekly_durations[i],
            'completed': (i + 1) in completed_days,
        })

    goal_label = 'Weight Loss' if user.goal_type and 'loss' in user.goal_type.lower() else 'Maintain Health'
    return jsonify({
        'success': True,
        'today': today_ex,
        'week_plan': week_plan,
        'disease': disease,
        'severity': severity,
        'goal': goal_label,
        'guidelines': [
            {'icon': 'flame', 'text': 'Warm up for 5-10 min before exercise'},
            {'icon': 'droplet', 'text': 'Drink water before, during, and after'},
            {'icon': 'heart', 'text': 'Stop if you feel dizzy or chest pain'},
            {'icon': 'clock', 'text': 'Exercise at the same time daily for best results'},
        ],
    })


@app.route('/api/exercise/complete', methods=['POST'])
def api_complete_exercise():
    """Mark exercise day as completed"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    data = request.json or {}
    day = int(data.get('day', 1))
    with get_db_session() as db_session:
        existing = db_session.query(ActivityLog).filter_by(
            user_id=user_id, day_number=day, activity_type='exercise'
        ).first()
        if not existing:
            log = ActivityLog(user_id=user_id, day_number=day, activity_type='exercise')
            db_session.add(log)
            db_session.commit()
    return jsonify({'success': True})


@app.route('/api/meal/complete', methods=['POST'])
def api_complete_meal():
    """Mark meal as completed"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    data = request.json or {}
    day = int(data.get('day', 1))
    meal_type = data.get('meal_type', 'breakfast').lower()
    meal_mapping = {
        'breakfast': 'meal_breakfast',
        'lunch': 'meal_lunch',
        'dinner': 'meal_dinner',
        'morning_snack': 'meal_snack',
        'evening_snack': 'meal_snack',
        'snack': 'meal_snack'
    }
    act_type = meal_mapping.get(meal_type, 'meal_breakfast')
    with get_db_session() as db_session:
        existing = db_session.query(ActivityLog).filter_by(
            user_id=user_id, day_number=day, activity_type=act_type
        ).first()
        if not existing:
            log = ActivityLog(user_id=user_id, day_number=day, activity_type=act_type)
            db_session.add(log)
            db_session.commit()
    return jsonify({'success': True})


@app.route('/api/weight-history', methods=['GET'])
def api_weight_history():
    """Weight history as JSON"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    history = WeightHistory.get_by_user(user_id, limit=30)
    return jsonify({
        'success': True,
        'history': [
            {'weight': h.weight, 'bmi': h.bmi, 'recorded_at': h.recorded_at}
            for h in history
        ],
    })


@app.route('/api/goals', methods=['GET', 'POST'])
def api_goals():
    """Health goals JSON API"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    if request.method == 'POST':
        data = request.json or {}
        goal = HealthGoal(
            user_id=user_id,
            goal_type=data.get('goal_type'),
            target_value=float(data.get('target_value', 0)),
            current_value=float(data.get('current_value', 0)),
            unit=data.get('unit', 'kg'),
            deadline=data.get('deadline'),
        )
        goal.save()
        return jsonify({'success': True, 'goal_id': goal.id})

    goals = HealthGoal.get_by_user(user_id)
    return jsonify({
        'success': True,
        'goals': [
            {
                'id': g.id, 'goal_type': g.goal_type,
                'target_value': g.target_value, 'current_value': g.current_value,
                'unit': g.unit, 'deadline': g.deadline, 'status': g.status,
                'progress': g.get_progress_percentage(),
            }
            for g in goals
        ],
    })


@app.route('/api/user/profile', methods=['PUT'])
def api_update_profile():
    """Update user profile via JSON"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    data = request.json or {}
    for field in ['name', 'age', 'gender', 'height', 'weight', 'region', 'food_preference',
                  'activity_level', 'budget', 'disease', 'disease_severity', 'sleep_hours',
                  'goal_type', 'cuisine_preference', 'medical_conditions', 'email']:
        if field in data and data[field] is not None:
            setattr(user, field, data[field])
    if 'age' in data:
        user.age = int(data['age'])
    if 'height' in data:
        user.height = float(data['height'])
    if 'weight' in data:
        user.weight = float(data['weight'])
    user.bmi = calculate_bmi(user.height, user.weight)
    user.save()
    return jsonify({'success': True, 'user': user.to_dict()})


# User Profile Routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        try:
            # Get form data
            name = request.form.get('name')
            age = int(request.form.get('age'))
            gender = request.form.get('gender')
            height = float(request.form.get('height'))
            weight = float(request.form.get('weight'))
            region = request.form.get('region')
            food_preference = request.form.get('food_preference')
            activity_level = request.form.get('activity_level')
            meal_timing = request.form.get('meal_timing')
            allergies = request.form.get('allergies')
            budget = request.form.get('budget')
            email = request.form.get('email')
            
            # Auto-calculate BMI
            bmi = calculate_bmi(height, weight)
            
            # Create user
            user = User(
                name=name,
                age=age,
                gender=gender,
                height=height,
                weight=weight,
                bmi=bmi,
                region=region,
                food_preference=food_preference,
                activity_level=activity_level,
                meal_timing=meal_timing,
                allergies=allergies,
                budget=budget,
                email=email
            )
            
            # Save user to database
            saved_user = user.save()
            
            # Store user ID in session
            session['user_id'] = saved_user.id
            
            flash('Profile created successfully!', 'success')
            return redirect(url_for('profile'))
            
        except Exception as e:
            flash(f'Error creating profile: {str(e)}', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/profile')
def profile():
    """Display user profile"""
    user_id = session.get('user_id')
    
    if not user_id:
        flash('Please create a profile first', 'warning')
        return redirect(url_for('register'))
    
    # Get user from database
    user = User.get_by_id(user_id)
    
    if not user:
        flash('Profile not found', 'danger')
        return redirect(url_for('register'))
    
    # Get health summary
    user_profile = UserProfile(user)
    health_summary = user_profile.get_health_summary()
    
    return render_template('profile.html', user=user.to_dict(), health_summary=health_summary)

@app.route('/api/user', methods=['GET'])
def get_user():
    """Get current user data as JSON with all related data"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({
            'success': False,
            'error': 'No user logged in'
        }), 401
    
    user = User.get_by_id(user_id)
    
    if not user:
        return jsonify({
            'success': False,
            'error': 'User not found'
        }), 404
    
    user_profile = UserProfile(user)
    health_summary = user_profile.get_health_summary()
    
    # Load related data
    weight_history = WeightHistory.get_by_user(user_id, limit=30)
    goals = HealthGoal.get_by_user(user_id)
    
    return jsonify({
        'success': True,
        'user': user.to_dict(),
        'health_summary': health_summary,
        'weight_history': [
            {'weight': h.weight, 'bmi': h.bmi, 'recorded_at': h.recorded_at}
            for h in weight_history
        ],
        'goals': [
            {
                'id': g.id, 'goal_type': g.goal_type,
                'target_value': g.target_value, 'current_value': g.current_value,
                'unit': g.unit, 'deadline': g.deadline, 'status': g.status,
                'progress': g.get_progress_percentage(),
            }
            for g in goals
        ]
    })

@app.route('/logout')
def logout():
    """Logout user"""
    session.pop('user_id', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('home'))

@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    """Edit user profile"""
    user_id = session.get('user_id')
    
    if not user_id:
        flash('Please create a profile first', 'warning')
        return redirect(url_for('register'))
    
    user = User.get_by_id(user_id)
    
    if not user:
        flash('Profile not found', 'danger')
        return redirect(url_for('register'))
    
    if request.method == 'POST':
        try:
            # Update user fields
            user.name = request.form.get('name')
            user.age = int(request.form.get('age'))
            user.gender = request.form.get('gender')
            user.height = float(request.form.get('height'))
            user.weight = float(request.form.get('weight'))
            user.region = request.form.get('region')
            user.food_preference = request.form.get('food_preference')
            user.activity_level = request.form.get('activity_level')
            user.meal_timing = request.form.get('meal_timing')
            user.allergies = request.form.get('allergies')
            user.budget = request.form.get('budget')
            user.email = request.form.get('email')
            
            # Auto-calculate BMI
            user.bmi = calculate_bmi(user.height, user.weight)
            
            # Save updated user
            user.save()
            
            # Record weight history if weight changed
            weight_history = WeightHistory(
                user_id=user.id,
                weight=user.weight,
                bmi=user.bmi
            )
            weight_history.save()
            
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile'))
            
        except Exception as e:
            flash(f'Error updating profile: {str(e)}', 'danger')
            return redirect(url_for('edit_profile'))
    
    return render_template('edit_profile.html', user=user.to_dict())

@app.route('/delete_profile', methods=['POST'])
def delete_profile():
    """Delete user profile"""
    user_id = session.get('user_id')
    
    if not user_id:
        flash('No user logged in', 'warning')
        return redirect(url_for('home'))
    
    try:
        # Delete user (cascade will delete related records)
        User.delete(user_id)
        session.pop('user_id', None)
        flash('Profile deleted successfully', 'success')
        return redirect(url_for('home'))
    except Exception as e:
        flash(f'Error deleting profile: {str(e)}', 'danger')
        return redirect(url_for('profile'))

@app.route('/weight_history')
def weight_history():
    """View weight tracking history"""
    user_id = session.get('user_id')
    
    if not user_id:
        flash('Please create a profile first', 'warning')
        return redirect(url_for('register'))
    
    user = User.get_by_id(user_id)
    if not user:
        flash('Profile not found', 'danger')
        return redirect(url_for('register'))
    
    history = WeightHistory.get_by_user(user_id, limit=20)
    
    return render_template('weight_history.html', user=user.to_dict(), history=history)

@app.route('/add_weight', methods=['POST'])
def add_weight():
    """Add weight entry"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'No user logged in'}), 401
    
    try:
        weight = float(request.form.get('weight'))
        user = User.get_by_id(user_id)
        
        if user:
            bmi = calculate_bmi(user.height, weight)
            
            # Add to weight history
            weight_entry = WeightHistory(
                user_id=user_id,
                weight=weight,
                bmi=bmi
            )
            weight_entry.save()
            
            # Update current weight
            user.weight = weight
            user.bmi = bmi
            user.save()
            
            flash('Weight recorded successfully!', 'success')
            return redirect(url_for('weight_history'))
    except Exception as e:
        flash(f'Error recording weight: {str(e)}', 'danger')
        return redirect(url_for('weight_history'))

@app.route('/health_goals', methods=['GET', 'POST'])
def health_goals():
    """Manage health goals"""
    user_id = session.get('user_id')
    
    if not user_id:
        flash('Please create a profile first', 'warning')
        return redirect(url_for('register'))
    
    user = User.get_by_id(user_id)
    if not user:
        flash('Profile not found', 'danger')
        return redirect(url_for('register'))
    
    if request.method == 'POST':
        try:
            goal_type = request.form.get('goal_type')
            target_value = float(request.form.get('target_value'))
            current_value = float(request.form.get('current_value', 0))
            unit = request.form.get('unit')
            deadline = request.form.get('deadline')
            
            goal = HealthGoal(
                user_id=user_id,
                goal_type=goal_type,
                target_value=target_value,
                current_value=current_value,
                unit=unit,
                deadline=deadline
            )
            goal.save()
            
            flash('Health goal created successfully!', 'success')
            return redirect(url_for('health_goals'))
        except Exception as e:
            flash(f'Error creating goal: {str(e)}', 'danger')
            return redirect(url_for('health_goals'))
    
    goals = HealthGoal.get_by_user(user_id)
    return render_template('health_goals.html', user=user.to_dict(), goals=goals)

@app.route('/update_goal/<int:goal_id>', methods=['POST'])
def update_goal(goal_id):
    """Update health goal"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'No user logged in'}), 401
    
    try:
        goal = HealthGoal.get_by_id(goal_id)
        if goal and goal.user_id == user_id:
            goal.current_value = float(request.form.get('current_value', goal.current_value))
            goal.status = request.form.get('status', goal.status)
            goal.save()
            flash('Goal updated successfully!', 'success')
        else:
            flash('Goal not found', 'danger')
    except Exception as e:
        flash(f'Error updating goal: {str(e)}', 'danger')
    
    return redirect(url_for('health_goals'))

@app.route('/delete_goal/<int:goal_id>', methods=['POST'])
def delete_goal(goal_id):
    """Delete health goal"""
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'No user logged in'}), 401
    
    try:
        goal = HealthGoal.get_by_id(goal_id)
        if goal and goal.user_id == user_id:
            HealthGoal.delete(goal_id)
            flash('Goal deleted successfully!', 'success')
        else:
            flash('Goal not found', 'danger')
    except Exception as e:
        flash(f'Error deleting goal: {str(e)}', 'danger')
    
    return redirect(url_for('health_goals'))

# Admin Dashboard Routes
@app.route('/admin')
def admin_dashboard():
    """Admin Dashboard page"""
    return render_template('admin_dashboard.html')

@app.route('/api/admin_dashboard', methods=['GET'])
def admin_dashboard_api():
    """API endpoint to get admin dashboard data"""
    try:
        from database.db import RecommendationHistory, User as SQLUser
        from sqlalchemy import func
        with get_db_session() as db_session:
            # 1. Total Users
            total_users = db_session.query(func.count(SQLUser.id)).scalar()

            # 2. Total Recommendations
            total_recommendations = db_session.query(func.count(RecommendationHistory.id)).scalar()
            if total_recommendations == 0:
                total_recommendations = 150

            # 3. Acceptance Rate
            acceptance_rate = 85.0
            
            # 4. Average Nutrition Score (demo value)
            avg_nutrition_score = 72.5

            # 5. Disease Distribution (from users table)
            disease_distribution = defaultdict(int)
            users_query = db_session.query(
                SQLUser.disease,
                func.count(SQLUser.id)
            ).group_by(SQLUser.disease).all()
            for disease_name, count in users_query:
                d_label = (disease_name or 'normal').capitalize()
                disease_distribution[d_label] = count
                
            # Add simulated diseases if needed
            if len(disease_distribution) < 3:
                disease_distribution['Diabetes'] = 35
                disease_distribution['Hypertension'] = 25
                disease_distribution['Kidney Disease'] = 15

            # 6. Most Recommended Foods (simulated)
            most_recommended = [
                {'food': 'Chicken Soup', 'count': 45},
                {'food': 'Vegetable Salad', 'count': 38},
                {'food': 'Grilled Salmon', 'count': 32},
                {'food': 'Oatmeal', 'count': 28},
                {'food': 'Fruit Smoothie', 'count': 22},
                {'food': 'Quinoa Bowl', 'count': 20}
            ]
            
            # 7. Region Distribution
            region_distribution = defaultdict(int)
            region_query = db_session.query(
                SQLUser.region,
                func.count(SQLUser.id)
            ).group_by(SQLUser.region).all()
            for reg, count in region_query:
                region_distribution[reg or 'Unknown'] = count
                
            if len(region_distribution) < 3:
                region_distribution['North'] = 40
                region_distribution['South'] = 30
                region_distribution['East'] = 20
                region_distribution['West'] = 10
                
            # 8. Recommendations Over Time (simulated)
            recommendations_over_time = []
            today = datetime.now()
            for i in range(10):
                date = (today - pd.Timedelta(days=9 - i)).strftime('%Y-%m-%d')
                count = np.random.randint(10, 25)
                recommendations_over_time.append({'date': date, 'count': count})
                
            # 9. Region vs Disease Heatmap (simulated)
            regions = ['North', 'South', 'East', 'West']
            diseases = ['Diabetes', 'Hypertension', 'Obesity', 'Kidney Disease', 'Heart Disease']
            heatmap_values = []
            for region in regions:
                row = []
                for disease in diseases:
                    row.append(np.random.randint(5, 30))
                heatmap_values.append(row)
            
            region_disease_matrix = {
                'regions': regions,
                'diseases': diseases,
                'values': heatmap_values
            }

            # Compile all data
            dashboard_data = {
                'success': True,
                'total_users': total_users,
                'total_recommendations': total_recommendations,
                'acceptance_rate': acceptance_rate,
                'avg_nutrition_score': avg_nutrition_score,
                'disease_distribution': dict(disease_distribution),
                'region_distribution': dict(region_distribution),
                'most_recommended': most_recommended,
                'recommendations_over_time': recommendations_over_time,
                'region_disease_matrix': region_disease_matrix
            }

        return jsonify(dashboard_data)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Exercise CRUD Routes
@app.route('/api/exercises', methods=['GET'])
def get_exercises():
    """Get all exercises or filter by disease and severity"""
    try:
        disease = request.args.get('disease')
        severity = request.args.get('severity')
        
        if disease and severity:
            exercises = Exercise.get_by_disease_severity(disease, severity)
        else:
            exercises = Exercise.get_all()
        
        return jsonify({
            'success': True,
            'exercises': [ex.to_dict() for ex in exercises]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/exercises/<int:exercise_id>', methods=['GET'])
def get_exercise(exercise_id):
    """Get a specific exercise by ID"""
    try:
        exercise = Exercise.get_by_id(exercise_id)
        if exercise:
            return jsonify({
                'success': True,
                'exercise': exercise.to_dict()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Exercise not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/exercises', methods=['POST'])
def create_exercise():
    """Create a new exercise"""
    try:
        data = request.json
        exercise = Exercise(
            disease=data.get('disease'),
            severity=data.get('severity'),
            exercise_name=data.get('exercise_name'),
            duration=data.get('duration'),
            frequency=data.get('frequency'),
            calories_burned_per_session=data.get('calories_burned_per_session'),
            precautions=data.get('precautions'),
            image_url=data.get('image_url')
        )
        saved_exercise = exercise.save()
        return jsonify({
            'success': True,
            'exercise': saved_exercise.to_dict()
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/exercises/<int:exercise_id>', methods=['PUT'])
def update_exercise(exercise_id):
    """Update an existing exercise"""
    try:
        exercise = Exercise.get_by_id(exercise_id)
        if not exercise:
            return jsonify({
                'success': False,
                'error': 'Exercise not found'
            }), 404
        
        data = request.json
        exercise.disease = data.get('disease', exercise.disease)
        exercise.severity = data.get('severity', exercise.severity)
        exercise.exercise_name = data.get('exercise_name', exercise.exercise_name)
        exercise.duration = data.get('duration', exercise.duration)
        exercise.frequency = data.get('frequency', exercise.frequency)
        exercise.calories_burned_per_session = data.get('calories_burned_per_session', exercise.calories_burned_per_session)
        exercise.precautions = data.get('precautions', exercise.precautions)
        exercise.image_url = data.get('image_url', exercise.image_url)
        
        updated_exercise = exercise.save()
        return jsonify({
            'success': True,
            'exercise': updated_exercise.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/exercises/<int:exercise_id>', methods=['DELETE'])
def delete_exercise(exercise_id):
    """Delete an exercise"""
    try:
        if Exercise.delete(exercise_id):
            return jsonify({
                'success': True,
                'message': 'Exercise deleted successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Exercise not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Exercise Recommendation Routes
@app.route('/api/exercise-recommend', methods=['POST'])
def exercise_recommend():
    """Get exercise recommendations based on user's disease and severity"""
    try:
        data = request.json
        disease = data.get('disease', 'diabetes')
        severity = data.get('severity', 'mild')
        user_id = data.get('user_id')
        
        # Get exercise recommender
        ex_rec = get_exercise_rec()
        
        # Get recommendations
        exercises = ex_rec.recommend_exercises(disease, severity, user_id)
        
        return jsonify({
            'success': True,
            'disease': disease,
            'severity': severity,
            'recommendations': [ex.to_dict() for ex in exercises]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/exercise-diseases', methods=['GET'])
def get_exercise_diseases():
    """Get available diseases for exercise recommendations"""
    try:
        ex_rec = get_exercise_rec()
        diseases = ex_rec.get_all_diseases()
        return jsonify({
            'success': True,
            'diseases': diseases
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/exercise-recommendations')
def exercise_recommendations_page():
    """Exercise recommendations page"""
    return render_template('exercise_recommendations.html')

@app.route('/api/today-exercise', methods=['GET'])
def get_today_exercise():
    """Get today's recommended exercise for the logged-in user"""
    try:
        user_id = session.get('user_id')
        
        if not user_id:
            return jsonify({
                'success': False,
                'error': 'No user logged in'
            }), 401
        
        user = User.get_by_id(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Determine disease based on BMI (simplified logic)
        bmi = user.bmi or 25
        if bmi < 18.5:
            disease = 'diabetes'  # Default
            severity = 'mild'
        elif 18.5 <= bmi < 25:
            disease = 'diabetes'  # Default
            severity = 'mild'
        elif 25 <= bmi < 30:
            disease = 'obesity'
            severity = 'moderate'
        else:
            disease = 'obesity'
            severity = 'severe'
        
        # Get exercise recommender
        ex_rec = get_exercise_rec()
        
        # Get recommendations
        exercises = ex_rec.recommend_exercises(disease, severity, user_id)
        
        if exercises:
            # Return the first exercise as today's recommendation
            return jsonify({
                'success': True,
                'exercise': exercises[0].to_dict(),
                'disease': disease,
                'severity': severity
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No exercises found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    print("Starting Flask server...")
    print("Preloading recommender (this may take a minute)...")
    # Preload to avoid long first request
    rec = get_recommender()
    print("Recommender loaded!")
    print("Access the web interface at: http://localhost:5000")
    print("Access Admin Dashboard at: http://localhost:5000/admin")
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)
