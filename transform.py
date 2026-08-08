import json

with open("neo_raw.json", "r") as f:
    all_asteroids = json.load(f)

print("Total raw asteroids:", len(all_asteroids))

rows = []
seen_names = set()

for asteroid in all_asteroids:
    name = asteroid["name"]
    if name in seen_names:
        continue

    seen_names.add(name)

    hazardous = asteroid["is_potentially_hazardous_asteroid"]

    diameter_min = asteroid["estimated_diameter"]["kilometers"]["estimated_diameter_min"]
    diameter_max = asteroid["estimated_diameter"]["kilometers"]["estimated_diameter_max"]

    approach = asteroid["close_approach_data"][0]

    approach_date = approach["close_approach_date"]
    velocity_kph_raw = float(approach["relative_velocity"]["kilometers_per_hour"])
    miss_distance_raw = float(approach["miss_distance"]["kilometers"])

    if diameter_min is None or velocity_kph_raw is None or miss_distance_raw is None:
        continue

    row = {
        "name": name,
        "is_hazardous": hazardous,
        "diameter_min_km": float(diameter_min),
        "diameter_max_km": float(diameter_max),
        "approach_date": approach_date,
        "velocity_kph":(velocity_kph_raw),
        "miss_distance_km": (miss_distance_raw)
    }
    
    if diameter_min <= 0 or diameter_max <= 0 or diameter_min > diameter_max:
        continue
    if velocity_kph_raw <= 0:
        continue
    if miss_distance_raw <= 0:
        continue

    rows.append(row)

print("Total clean rows:", len(rows))
print("First row example:", rows[0])

with open("neo_clean.json", "w") as f:
    json.dump(rows, f, indent=2)