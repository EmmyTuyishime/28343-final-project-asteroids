import json


def clean_asteroid(asteroid):
    """
    Takes one raw asteroid dict from the NASA API.
    Returns a cleaned row dict, or None if the asteroid should be dropped
    (missing data, invalid/out-of-range values).
    """
    name = asteroid["name"]
    hazardous = asteroid["is_potentially_hazardous_asteroid"]

    diameter_min = asteroid["estimated_diameter"]["kilometers"]["estimated_diameter_min"]
    diameter_max = asteroid["estimated_diameter"]["kilometers"]["estimated_diameter_max"]

    approach = asteroid["close_approach_data"][0]
    approach_date = approach["close_approach_date"]
    velocity_kph_raw = float(approach["relative_velocity"]["kilometers_per_hour"])
    miss_distance_raw = float(approach["miss_distance"]["kilometers"])

    # Rule 1: drop rows with missing key values
    if diameter_min is None or velocity_kph_raw is None or miss_distance_raw is None:
        return None

    # Rule 2: drop rows with impossible/out-of-range values
    if diameter_min <= 0 or diameter_max <= 0 or diameter_min > diameter_max:
        return None
    if velocity_kph_raw <= 0:
        return None
    if miss_distance_raw <= 0:
        return None

    return {
        "name": name,
        "is_hazardous": hazardous,
        "diameter_min_km": float(diameter_min),
        "diameter_max_km": float(diameter_max),
        "approach_date": approach_date,
        "velocity_kph": velocity_kph_raw,
        "miss_distance_km": miss_distance_raw
    }


def run_transform():
    """Reads neo_raw.json, cleans it, writes neo_clean.json. This is your pipeline step."""
    with open("neo_raw.json", "r") as f:
        all_asteroids = json.load(f)

    print("Total raw asteroids:", len(all_asteroids))

    rows = []
    seen_names = set()

    for asteroid in all_asteroids:
        if asteroid["name"] in seen_names:
            continue
        seen_names.add(asteroid["name"])

        cleaned = clean_asteroid(asteroid)
        if cleaned is not None:
            rows.append(cleaned)

    print("Total clean rows:", len(rows))
    if rows:
        print("First row example:", rows[0])

    with open("neo_clean.json", "w") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    run_transform()