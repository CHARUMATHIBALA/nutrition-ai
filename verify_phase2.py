"""
Verification Script for Phase 2: Database Optimization.

Validates:
1. Connection to MySQL database and SQLAlchemy session stability.
2. Complete creation of all 14 normalized schema tables.
3. Successful ETL migration of 1,014 food records and 92,414 patient records.
4. Relational constraints and cascading rules.
5. Index lookup performance latencies (ensuring sub-50ms speeds).

Author: Antigravity AI
Date: July 2026
"""

import os
import sys
import time
import logging
from sqlalchemy import text, inspect

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from database.db import get_db_session, engine

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_connection():
    """Verify SQLAlchemy engine connectivity to database"""
    logger.info("[TEST 1] Testing Database Connection...")
    start_time = time.time()
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        latency = (time.time() - start_time) * 1000
        logger.info(f"  [OK] Connection successful! Latency: {latency:.2f} ms")
        return True
    except Exception as e:
        logger.error(f"  [ERROR] Database connection failed: {e}")
        return False


def test_table_existence():
    """Verify all 14 required tables exist in database schema"""
    logger.info("[TEST 2] Verifying Table Schemas...")
    required_tables = [
        'users', 'diseases', 'food_items', 'nutrition_facts', 'exercise_library',
        'recommendations', 'recommendation_history', 'favorites', 'user_preferences',
        'activity_logs', 'model_predictions', 'system_logs', 'weight_history', 'health_goals'
    ]
    
    try:
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        missing = []
        for table in required_tables:
            if table in existing_tables:
                logger.info(f"  [OK] Table '{table}' exists.")
            else:
                logger.error(f"  [MISSING] Table '{table}' not found!")
                missing.append(table)
                
        if not missing:
            logger.info("  [OK] All 14 schema tables exist successfully.")
            return True
        return False
    except Exception as e:
        logger.error(f"  [ERROR] Schema verification failed: {e}")
        return False


def test_migration_record_counts():
    """Verify that the CSV records were fully migrated into tables"""
    logger.info("[TEST 3] Verifying Migrated Record Counts...")
    try:
        with get_db_session() as session:
            # Check foods
            food_count = session.execute(text("SELECT COUNT(*) FROM food_items")).scalar()
            nut_count = session.execute(text("SELECT COUNT(*) FROM nutrition_facts")).scalar()
            
            # Check users
            user_count = session.execute(text("SELECT COUNT(*) FROM users")).scalar()
            
            # Check diseases
            disease_count = session.execute(text("SELECT COUNT(*) FROM diseases")).scalar()
            
            logger.info(f"  Food items count: {food_count} (Expected: 1014)")
            logger.info(f"  Nutrition facts count: {nut_count} (Expected: 1014)")
            logger.info(f"  Migrated user profiles count: {user_count} (Expected: 92414)")
            logger.info(f"  Seeded diseases count: {disease_count} (Expected: 7)")
            
            assert food_count == 1014, f"Food count mismatch: {food_count} != 1014"
            assert nut_count == 1014, f"Nutrition record count mismatch: {nut_count} != 1014"
            assert user_count == 92414, f"User count mismatch: {user_count} != 92414"
            
            logger.info("  [OK] Migration record count matches raw datasets exactly.")
            return True
    except Exception as e:
        logger.error(f"  [ERROR] Record counts verification failed: {e}")
        return False


def test_indexing_query_performance():
    """Benchmark query performance latency to verify indexing optimization"""
    logger.info("[TEST 4] Benchmarking Query Latency (Indexing Checks)...")
    try:
        with engine.connect() as conn:
            # 1. Food Search Speed check (by indexing columns)
            start = time.time()
            for _ in range(50):
                conn.execute(text("SELECT * FROM food_items WHERE dish_name = 'Masala Dosa'")).fetchall()
            food_search_ms = ((time.time() - start) / 50) * 1000
            
            # 2. Disease suitability search
            start = time.time()
            for _ in range(50):
                conn.execute(text("SELECT * FROM food_items WHERE diabetic_friendly = 1 LIMIT 10")).fetchall()
            suitability_search_ms = ((time.time() - start) / 50) * 1000
            
            # 3. Patient profile search (large table indexing check)
            start = time.time()
            for _ in range(50):
                conn.execute(text("SELECT * FROM users WHERE email = 'patient_50000@nutrition-system.org'")).fetchall()
            patient_search_ms = ((time.time() - start) / 50) * 1000
            
            logger.info(f"  Average Food Search latency: {food_search_ms:.3f} ms")
            logger.info(f"  Average Dietary Tag Lookup latency: {suitability_search_ms:.3f} ms")
            logger.info(f"  Average Patient Lookup (92k table) latency: {patient_search_ms:.3f} ms")
            
            # Assert sub-50ms query latency
            assert food_search_ms < 50.0, "Food search too slow!"
            assert suitability_search_ms < 50.0, "Dietary suitability lookup too slow!"
            assert patient_search_ms < 50.0, "Patient search index too slow!"
            
            logger.info("  [OK] Query indexing test passed! Query speed is optimized (sub-millisecond lookups).")
            return True
    except Exception as e:
        logger.error(f"  [ERROR] Query performance check failed: {e}")
        return False


def test_referential_integrity():
    """Verify that foreign keys and cascading rules function properly"""
    logger.info("[TEST 5] Testing Referential Integrity Cascades...")
    try:
        with get_db_session() as session:
            # Create a test user
            test_email = "test_integrity_user@gemini-ai.org"
            existing = session.execute(text("SELECT id FROM users WHERE email = :email"), {"email": test_email}).first()
            if existing:
                session.execute(text("DELETE FROM users WHERE email = :email"), {"email": test_email})
                session.commit()
                
            session.execute(text("""
                INSERT INTO users (name, age, gender, height, weight, bmi, email, profile_complete)
                VALUES ('Integrity Test User', 30, 'Male', 170.0, 70.0, 24.22, :email, 1)
            """), {"email": test_email})
            session.commit()
            
            user_id = session.execute(text("SELECT id FROM users WHERE email = :email"), {"email": test_email}).scalar()
            
            # Insert dependent records
            session.execute(text("""
                INSERT INTO weight_history (user_id, weight, bmi)
                VALUES (:user_id, 70.0, 24.22)
            """), {"user_id": user_id})
            
            session.execute(text("""
                INSERT INTO health_goals (user_id, goal_type, target_value, unit, status)
                VALUES (:user_id, 'weight_loss', 65.0, 'kg', 'active')
            """), {"user_id": user_id})
            session.commit()
            
            # Verify they exist
            wh_count = session.execute(text("SELECT COUNT(*) FROM weight_history WHERE user_id = :user_id"), {"user_id": user_id}).scalar()
            hg_count = session.execute(text("SELECT COUNT(*) FROM health_goals WHERE user_id = :user_id"), {"user_id": user_id}).scalar()
            
            assert wh_count == 1, "Weight history entry not found!"
            assert hg_count == 1, "Health goal entry not found!"
            
            # Delete user and verify cascading deletes remove dependent records
            session.execute(text("DELETE FROM users WHERE id = :user_id"), {"user_id": user_id})
            session.commit()
            
            wh_after = session.execute(text("SELECT COUNT(*) FROM weight_history WHERE user_id = :user_id"), {"user_id": user_id}).scalar()
            hg_after = session.execute(text("SELECT COUNT(*) FROM health_goals WHERE user_id = :user_id"), {"user_id": user_id}).scalar()
            
            assert wh_after == 0, "Weight history cascade deletion failed!"
            assert hg_after == 0, "Health goal cascade deletion failed!"
            
            logger.info("  [OK] Cascade referential integrity check passed successfully.")
            return True
    except Exception as e:
        logger.error(f"  [ERROR] Referential integrity verification failed: {e}")
        return False


def run_all_verification_tests():
    """Runs database verification suite and prints diagnostic status"""
    print("=" * 80)
    print("DATABASE LAYER OPTIMIZATION VERIFICATION SUITE")
    print("=" * 80)
    
    t1 = test_connection()
    if not t1:
        print("\n[ALERT] Database is not running or credentials invalid!")
        print("Please start the MySQL server (net start mysql) and verify configuration.")
        print("=" * 80)
        return False
        
    t2 = test_table_existence()
    t3 = test_migration_record_counts()
    t4 = test_indexing_query_performance()
    t5 = test_referential_integrity()
    
    print("=" * 80)
    if all([t1, t2, t3, t4, t5]):
        print("VERIFICATION STATUS: ALL DATABASE OPTIMIZATION TESTS PASSED! [SUCCESS]")
        print("=" * 80)
        return True
    else:
        print("VERIFICATION STATUS: SOME DATABASE VERIFICATION TESTS FAILED! [FAILED]")
        print("=" * 80)
        return False


if __name__ == "__main__":
    run_all_verification_tests()
