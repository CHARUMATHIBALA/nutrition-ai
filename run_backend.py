
import sys
import os

# Add root directory to path so that backend module is found
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import app, get_recommender

if __name__ == "__main__":
    print("Starting Flask server from root directory...")
    print("Preloading recommender (this may take a minute)...")
    rec = get_recommender()
    print("Recommender loaded!")
    print("Access the web interface at: http://localhost:5000")
    print("Access Admin Dashboard at: http://localhost:5000/admin")
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)

