
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import get_recommender

print("Loading recommender...")
rec = get_recommender()
print("Calling recommend...")
foods_df, metadata = rec.recommend(disease="diabetes", severity="mild", top_n=5)
print("Foods dataframe columns:")
print(foods_df.columns.tolist())
print("\nFirst row:")
print(foods_df.iloc[0])
