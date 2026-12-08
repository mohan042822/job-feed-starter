
"""Utilities for loading, cleaning, and searching the fresher job feed."""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


TRACKING_PARAMETERS = {
    "fbclid",
    "gclid",
    "dclid",
    "msclkid",
    "mc_cid",
    "mc_eid",
    "igshid",
}


def load(path: str | Path = "data/jobs.json") -> list[dict[str, Any]]:
    """Load and validate job records from a JSON file."""

    file_path = Path(path)

    if not file_path.is_absolute() and not file_path.exists():
        project_path = Path(__file__).resolve().parent.parent / file_path

        if project_path.exists():
            file_path = project_path

    with file_path.open("r", encoding="utf-8") as file:
        jobs = json.load(file)

    if not isinstance(jobs, list):
        raise ValueError(
            "The jobs JSON file must contain a list of job records."
        )

    if not all(isinstance(job, dict) for job in jobs):
        raise ValueError(
            "Every job record must be a JSON object."
        )

    return jobs


def normalize_city(city: str | None) -> str:
    """Normalize city names and known aliases."""

    if city is None:
        return ""

    normalized = " ".join(str(city).strip().split())

    if not normalized:
        return ""

    alias_key = normalized.casefold()

    return CITY_ALIASES.get(alias_key, normalized.title())


def min_years(experience: str | None) -> int | float | None:
    """Return the minimum experience requirement."""

    if experience is None:
        return None

    label = str(experience).strip().casefold()

    if not label:
        return None

    if "fresher" in label or "intern" in label:
        return 0

    numbers = re.findall(r"\d+(?:\.\d+)?", label)

    if not numbers:
        return None

    lowest = min(float(number) for number in numbers)

    return int(lowest) if lowest.is_integer() else lowest


def is_fresher(job: dict[str, Any]) -> bool:
    """Check whether a job accepts candidates with 0 or 1 years' experience."""

    years = min_years(job.get("experience"))

    return years is not None and years <= 1


def _clean_text(value: Any) -> str:
    """Normalize text for case-insensitive comparison."""

    if value is None:
        return ""

    return " ".join(str(value).split()).casefold()


def _normalize_url(url: Any) -> str:
    """Normalize URLs and remove tracking parameters."""

    if url is None:
        return ""

    raw_url = str(url).strip()

    if not raw_url:
        return ""

    try:
        parsed = urlsplit(raw_url)

        query_parameters = [
            (key, value)
            for key, value in parse_qsl(
                parsed.query,
                keep_blank_values=True
            )
            if not (
                key.casefold().startswith("utm_")
                or key.casefold() in TRACKING_PARAMETERS
            )
        ]

        # Query parameter order should not affect duplicate detection.
        query_parameters.sort()

        path = parsed.path.rstrip("/") or "/"

        normalized = urlunsplit((
            parsed.scheme.casefold(),
            parsed.netloc.casefold(),
            path,
            urlencode(query_parameters),
            ""
        ))

        return normalized

    except ValueError:
        return raw_url.casefold()


def dedupe(jobs: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove duplicate jobs using normalized URLs and job identity."""

    seen_urls = set()
    seen_identities = set()
    unique_jobs = []

    for job in jobs:

        # Normalize the city before building the identity.
        company = _clean_text(job.get("company"))
        title = _clean_text(job.get("title"))
        city = _clean_text(normalize_city(job.get("city")))

        normalized_url = _normalize_url(job.get("url"))

        identity = (company, title, city)

        # Only use identity when all three fields are available.
        complete_identity = all(identity)

        duplicate_by_url = (
            bool(normalized_url)
            and normalized_url in seen_urls
        )

        duplicate_by_identity = (
            complete_identity
            and identity in seen_identities
        )

        if duplicate_by_url or duplicate_by_identity:
            continue

        if normalized_url:
            seen_urls.add(normalized_url)

        if complete_identity:
            seen_identities.add(identity)

        unique_jobs.append(job)

    return unique_jobs


def fresher_feed(
    jobs: Iterable[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Return unique fresher jobs with normalized city names."""

    return [
        dict(job, city=normalize_city(job.get("city")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def _posted_sort_value(job: dict[str, Any]) -> tuple[int, str]:
    """Generate a sorting key from the job posting date."""

    raw_date = job.get("posted_on")

    if not raw_date:
        return (0, "")

    try:
        parsed = date.fromisoformat(str(raw_date)[:10])
        return (1, parsed.isoformat())

    except (TypeError, ValueError):

        try:
            parsed_datetime = datetime.fromisoformat(
                str(raw_date).replace("Z", "+00:00")
            )

            return (1, parsed_datetime.date().isoformat())

        except (TypeError, ValueError):
            return (0, "")


def search(
    jobs: Iterable[dict[str, Any]],
    city: str | None = None,
    role_contains: str | None = None,
    fresher_only: bool = True,
) -> list[dict[str, Any]]:
    """Search jobs using city, role, and fresher filters."""

    if fresher_only:
        results = fresher_feed(jobs)

    else:
        results = [
            dict(job, city=normalize_city(job.get("city")))
            for job in dedupe(jobs)
        ]

    # Filter by city.
    requested_city = normalize_city(city)

    if requested_city:
        city_key = _clean_text(requested_city)

        results = [
            job for job in results
            if _clean_text(job.get("city")) == city_key
        ]

    # Filter by job title.
    role_query = _clean_text(role_contains)

    if role_query:
        results = [
            job for job in results
            if role_query in _clean_text(job.get("title"))
        ]

    # Sort newest jobs first. Missing or invalid dates go last.
    results.sort(
        key=_posted_sort_value,
        reverse=True
    )

    return results
