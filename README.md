
# JobFeed — Fresher Job Search

JobFeed is a Python and FastAPI application that cleans a JSON job dataset and provides a fresher-focused job search API. It also includes a mobile-first frontend built with HTML, CSS and JavaScript.

The included dataset contains 325 fictional job posts for development and testing. It is not a live job feed.

## Features

- Fresher job filtering
- Experience range parsing
- Case-insensitive city normalization
- Duplicate job detection
- URL tracking parameter normalization
- City and job-title search
- Newest-first sorting
- FastAPI REST API
- Responsive frontend

## Requirements

- Python 3.10 or newer
- pip

## Installation

Clone the repository and open its root directory.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run tests

```bash
python -m pytest -q
```

## Start the application

```bash
uvicorn jobfeed.api:app --reload
```

Open the frontend:

http://127.0.0.1:8000/

Open API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| GET | /jobs | Fresher jobs |
| GET | /jobs?city=Pune | Filter by city |
| GET | /jobs?q=analyst | Search job titles |
| GET | /jobs?city=Pune&q=analyst | Combined search |
| GET | /jobs?fresher_only=false | Include all experience levels |

## Search Function

The required search function is implemented in:

`jobfeed/feed.py`

```python
search(
    jobs,
    city=None,
    role_contains=None,
    fresher_only=True
)
```

The API uses this function to filter and return JSON results sorted newest first.
