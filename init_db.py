
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db import init_mysql_tables
from database.seed import seed_exercise_library

def main():
    print("Initializing database tables...")
    init_mysql_tables()
    print("Seeding exercise library...")
    seed_exercise_library()
    print("Database initialization complete!")

if __name__ == "__main__":
    main()
