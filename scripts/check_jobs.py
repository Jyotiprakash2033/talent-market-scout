
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

app_id = os.getenv("ADZUNA_APP_ID")
app_key = os.getenv("ADZUNA_APP_KEY")

if not app_id or not app_key:
    raise ValueError("Adzuna credentials are missing from .env")

url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

params = {
    "app_id": app_id,
    "app_key": app_key,
    "results_per_page": 5,
    "what": "Data Analyst",
    "where": "Bangalore",
}

try:
    response = httpx.get(url, params=params, timeout=30)

    if response.status_code != 200:
        print(f"API request failed: HTTP {response.status_code}")
        raise SystemExit(1)

    data = response.json()
    postings = data.get("results", [])

    print("Adzuna API connected successfully")
    print("Reported matching jobs:", data.get("count", 0))
    print("Retrieved postings:", len(postings))

    for job in postings:
        print("\nTitle:", job.get("title"))
        print("Company:", job.get("company", {}).get("display_name"))
        print("Location:", job.get("location", {}).get("display_name"))
        print("Minimum salary:", job.get("salary_min"))
        print("Maximum salary:", job.get("salary_max"))
        print("Salary predicted:", job.get("salary_is_predicted"))
        print("Posted:", job.get("created"))

except httpx.RequestError as error:
    print("Connection failed:", type(error).__name__)
    raise SystemExit(1)
