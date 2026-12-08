
# Development Notes
1. Fixed experience parsing to use the minimum number in an experience range.
2. Made city normalization and aliases case-insensitive.
3. Improved duplicate detection using normalized URLs and job identity.
4. Implemented the required search() function with city, title and fresher filters.
5. Sorted job results by posting date, newest first.
6. Added a FastAPI GET /jobs endpoint.
7. Built a mobile-first frontend with city filtering and job-title search.
8. Made the frontend independently deployable using the bundled jobs.json dataset.
