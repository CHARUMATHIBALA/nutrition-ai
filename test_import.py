
import time
import os
import sys

start = time.time()
print("Start importing...")

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
print("Path added")
from recommendation.recommendation import HybridRecommendationSystem
print("Imported HybridRecommendationSystem in", time.time() - start, "seconds")
csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datasets/cleaned_dataset.csv')
print("Path to csv:", csv_path)
start2 = time.time()
hr = HybridRecommendationSystem(csv_path)
print("Initialized HybridRecommendationSystem in", time.time() - start2, "seconds")
print("Total time:", time.time() - start)
