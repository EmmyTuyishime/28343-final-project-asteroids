import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

conn = psycopg2.connect(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT
)
cur = conn.cursor()

# ---- 1. Create raw table (untouched data, one row per asteroid, as JSON) ----
cur.execute("""
    CREATE TABLE IF NOT EXISTS raw_asteroids (
        name TEXT,
        raw_data JSONB
    )
""")

with open("neo_raw.json", "r") as f:
    raw_asteroids = json.load(f)

for asteroid in raw_asteroids:
    cur.execute("""
        INSERT INTO raw_asteroids (name, raw_data)
        VALUES (%s, %s)
        ON CONFLICT DO NOTHING
    """, (asteroid["name"], json.dumps(asteroid)))

print("Raw rows inserted:", len(raw_asteroids))

# ---- 2. Create cleaned table (flattened, validated data) ----
cur.execute("""
    CREATE TABLE IF NOT EXISTS cleaned_asteroids (
        name TEXT PRIMARY KEY,
        is_hazardous BOOLEAN,
        diameter_min_km FLOAT,
        diameter_max_km FLOAT,
        approach_date DATE,
        velocity_kph FLOAT,
        miss_distance_km FLOAT
    )
""")

with open("neo_clean.json", "r") as f:
    clean_rows = json.load(f)

for row in clean_rows:
    cur.execute("""
        INSERT INTO cleaned_asteroids
        (name, is_hazardous, diameter_min_km, diameter_max_km, approach_date, velocity_kph, miss_distance_km)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (name) DO UPDATE SET
            is_hazardous = EXCLUDED.is_hazardous,
            diameter_min_km = EXCLUDED.diameter_min_km,
            diameter_max_km = EXCLUDED.diameter_max_km,
            approach_date = EXCLUDED.approach_date,
            velocity_kph = EXCLUDED.velocity_kph,
            miss_distance_km = EXCLUDED.miss_distance_km
    """, (
        row["name"], row["is_hazardous"], row["diameter_min_km"], row["diameter_max_km"],
        row["approach_date"], row["velocity_kph"], row["miss_distance_km"]
    ))

print("Cleaned rows inserted/updated:", len(clean_rows))

conn.commit()
cur.close()
conn.close()
print("Done — data loaded into PostgreSQL")