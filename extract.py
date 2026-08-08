import requests
import os
import json
import time
import logging
from datetime import date, timedelta
from dotenv import load_dotenv

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s %(levelname)s %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S"
)

load_dotenv()

API_KEY = os.getenv("NASA_API_KEY")
API_URL = "https://api.nasa.gov/neo/rest/v1/feed"

all_asteroids = []

start = date(2026, 1, 1)
end = date.today()

current = start
while current < end:
    week_end = current + timedelta(days=6)

    params = {
        "api_key": API_KEY,
        "start_date": current.isoformat(),
        "end_date": week_end.isoformat()
    }

    attempt = 1
    max_attempts = 3
    success = False

    while attempt <= max_attempts and not success:
        response = requests.get(API_URL, params=params)

        if response.status_code == 200:
            logging.info(f"{current} to {week_end} -> status 200 (attempt {attempt})")
            success = True
        else:
            logging.warning(f"{current} to {week_end} -> status {response.status_code} (attempt {attempt})")
            attempt = attempt + 1
            time.sleep(2 ** attempt)  # wait 4s, then 8s, then 16s between retries

    if not success:
        logging.error(f"{current} to {week_end} -> failed after {max_attempts} attempts, skipping this week")
        current = week_end + timedelta(days=1)
        continue

    data = response.json()
    for day in data["near_earth_objects"]:
        all_asteroids.extend(data["near_earth_objects"][day])

    current = week_end + timedelta(days=1)
    time.sleep(1)

logging.info(f"Total asteroids collected: {len(all_asteroids)}")

with open("neo_raw.json", "w") as f:
    json.dump(all_asteroids, f, indent=2)