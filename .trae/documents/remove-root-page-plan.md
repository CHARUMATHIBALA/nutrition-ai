# Plan to Remove the Root HTML Page

## Summary
Remove the root route (/) that serves the old nutrition recommendation system HTML page, since we now have the React + Vite frontend.

## Files to Modify
- `backend/app.py`: Remove or modify the @app.route('/') endpoint
- Optional: Remove unused template files

## Steps
1. Update the root route in app.py to either redirect to another page or just return a simple message
2. Verify the change works

## Dependencies
None - just modifying existing code
