# NOTES.md

1. **What broke:** Fresher jobs were incorrectly excluded due to experience parsing issues.
2. Experience ranges such as `0-2 yrs` and `1-3 years` were not evaluated using the lowest number.
3. City aliases and duplicate detection were case-sensitive, causing inconsistent results.
4. **What changed:** Updated `feed.py` to fix fresher detection, experience parsing, city normalization, and duplicate removal.
5. Added URL normalization to ignore tracking parameters when identifying duplicate jobs.
6. Implemented job search with city and role filters, fresher-only filtering, and newest-first sorting.
7. Added a FastAPI endpoint (`GET /jobs`) to serve filtered job records as JSON.
8. Updated the frontend to support static JSON loading and FastAPI fallback, with search and city filtering.
9. **What was avoided:** Kept the existing project structure and test files unchanged; avoided unnecessary dependencies and build tools.