
const searchForm = document.getElementById("searchForm");
const searchInput = document.getElementById("searchInput");
const cityFilter = document.getElementById("cityFilter");

const jobsContainer = document.getElementById("jobsContainer");
const loading = document.getElementById("loading");
const errorMessage = document.getElementById("error");
const noResults = document.getElementById("noResults");
const jobCount = document.getElementById("jobCount");

let allJobs = [];

// Normalize city names
function normalizeCity(city) {
    const value = String(city || "").trim().replace(/\s+/g, " ");

    const aliases = {
        "bangalore": "Bengaluru",
        "gurgaon": "Gurugram",
        "delhi": "New Delhi",
        "navi mumbai": "Mumbai"
    };

    return aliases[value.toLowerCase()] ||
        value.replace(/\b\w/g, char => char.toUpperCase());
}

// Check whether a job is suitable for freshers
function isFresher(job) {
    const experience = String(job.experience || "").toLowerCase();

    if (
        experience.includes("fresher") ||
        experience.includes("intern")
    ) {
        return true;
    }

    const numbers = experience.match(/\d+(?:\.\d+)?/g);

    if (!numbers) {
        return false;
    }

    return Math.min(...numbers.map(Number)) <= 1;
}

// Normalize URLs for duplicate detection
function normalizeUrl(url) {
    if (!url) return "";

    try {
        const parsed = new URL(url);

        const trackingParams = [
            "fbclid",
            "gclid",
            "dclid",
            "msclkid",
            "mc_cid",
            "mc_eid",
            "igshid"
        ];

        [...parsed.searchParams.keys()].forEach(key => {
            if (
                key.toLowerCase().startsWith("utm_") ||
                trackingParams.includes(key.toLowerCase())
            ) {
                parsed.searchParams.delete(key);
            }
        });

        parsed.hash = "";
        parsed.pathname = parsed.pathname.replace(/\/+$/, "");

        return parsed.toString().toLowerCase();

    } catch {
        return String(url)
            .trim()
            .toLowerCase()
            .replace(/\/+$/, "");
    }
}

// Filter and remove duplicate fresher jobs
function getFresherJobs(jobs) {
    const seenUrls = new Set();
    const seenIdentities = new Set();
    const uniqueJobs = [];

    for (const job of jobs) {
        if (!isFresher(job)) continue;

        const normalizedJob = {
            ...job,
            city: normalizeCity(job.city)
        };

        const url = normalizeUrl(job.url);

        const identity = [
            job.company,
            job.title,
            normalizedJob.city
        ].map(value =>
            String(value || "").trim().toLowerCase()
        );

        const completeIdentity = identity.every(Boolean);
        const identityKey = identity.join("|");

        if (
            (url && seenUrls.has(url)) ||
            (completeIdentity && seenIdentities.has(identityKey))
        ) {
            continue;
        }

        if (url) {
            seenUrls.add(url);
        }

        if (completeIdentity) {
            seenIdentities.add(identityKey);
        }

        uniqueJobs.push(normalizedJob);
    }

    return uniqueJobs.sort((a, b) => {
        const dateA = Date.parse(a.posted_on || "");
        const dateB = Date.parse(b.posted_on || "");

        if (Number.isNaN(dateA) && Number.isNaN(dateB)) return 0;
        if (Number.isNaN(dateA)) return 1;
        if (Number.isNaN(dateB)) return -1;

        return dateB - dateA;
    });
}

// Load jobs from FastAPI

// Load jobs from static JSON first, with FastAPI fallback
async function loadJobs() {
    try {
        loading.classList.remove("hidden");
        errorMessage.classList.add("hidden");

        let jobs;

        try {
            // Netlify and other static hosting
            const staticResponse = await fetch("./jobs.json");

            if (!staticResponse.ok) {
                throw new Error("Static jobs file unavailable");
            }

            jobs = await staticResponse.json();

            if (!Array.isArray(jobs)) {
                throw new Error("Invalid static jobs response");
            }

        } catch (staticError) {
            // Fallback for the existing FastAPI backend
            const apiResponse = await fetch("/jobs");

            if (!apiResponse.ok) {
                throw new Error(`Server returned ${apiResponse.status}`);
            }

            jobs = await apiResponse.json();

            if (!Array.isArray(jobs)) {
                throw new Error("Invalid API jobs response");
            }
        }

        allJobs = getFresherJobs(jobs);

        loading.classList.add("hidden");
        applyFilters();

    } catch (error) {
        loading.classList.add("hidden");

        errorMessage.textContent =
            "Unable to load jobs. Please check the jobs data file or server.";

        errorMessage.classList.remove("hidden");

        console.error("Job loading error:", error);
    }
}

// Apply city and search filters
function applyFilters() {
    const selectedCity = normalizeCity(cityFilter.value);
    const query = searchInput.value.trim().toLowerCase();

    const filteredJobs = allJobs.filter(job => {
        const cityMatches =
            !selectedCity ||
            job.city.toLowerCase() === selectedCity.toLowerCase();

        const titleMatches =
            !query ||
            String(job.title || "").toLowerCase().includes(query);

        return cityMatches && titleMatches;
    });

    jobCount.textContent = `${filteredJobs.length} Jobs Found`;

    jobsContainer.replaceChildren();
    noResults.classList.add("hidden");

    if (filteredJobs.length === 0) {
        noResults.classList.remove("hidden");
        return;
    }

    displayJobs(filteredJobs);
}

// Display job cards
function displayJobs(jobs) {
    jobsContainer.replaceChildren();

    jobs.forEach(job => {
        const card = document.createElement("article");
        card.className = "job-card";

        const title = document.createElement("h3");
        title.textContent = job.title || "Untitled Position";

        const company = document.createElement("p");
        company.className = "company";
        company.textContent = job.company || "Company not specified";

        const details = document.createElement("div");
        details.className = "job-details";

        const city = document.createElement("span");
        city.className = "job-tag";
        city.textContent = job.city || "Location unavailable";

        const experience = document.createElement("span");
        experience.className = "job-tag";
        experience.textContent =
            job.experience || "Experience not specified";

        const posted = document.createElement("p");
        posted.className = "posted-date";
        posted.textContent =
            `Posted: ${job.posted_on || "Date unavailable"}`;

        details.append(city, experience);

        card.append(title, company, details, posted);

        // Add Apply Now link when URL is valid
        if (job.url) {
            try {
                const url = new URL(job.url);

                if (
                    url.protocol === "https:" ||
                    url.protocol === "http:"
                ) {
                    const apply = document.createElement("a");

                    apply.className = "apply-button";
                    apply.textContent = "Apply Now";
                    apply.href = url.href;
                    apply.target = "_blank";
                    apply.rel = "noopener noreferrer";

                    card.appendChild(apply);
                }
            } catch {
                // Ignore invalid application URLs
            }
        }

        jobsContainer.appendChild(card);
    });
}

// Search form submission
searchForm.addEventListener("submit", event => {
    event.preventDefault();
    applyFilters();
});

// City filter
cityFilter.addEventListener("change", applyFilters);

// Load jobs when page opens
loadJobs();
