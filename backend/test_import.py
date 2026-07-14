
import sys
import os

print("Current sys.path:")
for p in sys.path:
    print(f"  - {p}")

# Add the project root
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

print("\nAfter adding project root:")
for p in sys.path:
    print(f"  - {p}")

print("\nTrying to import database.db...")
try:
    from database.db import get_db_session
    print("SUCCESS!")
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    import traceback
    print(traceback.format_exc())
