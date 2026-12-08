
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from jobfeed.feed import load, search


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "jobs.json"
FRONTEND_DIR = BASE_DIR / "frontend"


# Initialize FastAPI
app = FastAPI(
    title="Job Feed API",
    description="Fresher Job Search API",
    version="1.0.0"
)


# Serve frontend CSS and JavaScript
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


# Homepage
@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


# Health check
@app.get("/health")
def health():
    return {"status": "healthy"}


# Get and filter jobs
@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None),
    fresher_only: bool = Query(default=True)
):
    try:
        jobs = load(DATA_FILE)

        results = search(
            jobs=jobs,
            city=city,
            role_contains=q,
            fresher_only=fresher_only
        )

        return results

    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
