import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Connect to LOCAL database (source)
local_conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
local_cur = local_conn.cursor()

print("Reading data from local database...")
local_cur.execute("SELECT name, is_hazardous, diameter_min_km, diameter_max_km, approach_date, velocity_kph, miss_distance_km FROM cleaned_asteroids;")
rows = local_cur.fetchall()
print(f"Found {len(rows)} rows locally.")

local_cur.close()
local_conn.close()

# Connect to NEON database (destination)
neon_conn = psycopg2.connect(os.getenv("NEON_DATABASE_URL"))
neon_cur = neon_conn.cursor()

print("Creating table on Neon (if it doesn't exist)...")
neon_cur.execute("""
    CREATE TABLE IF NOT EXISTS cleaned_asteroids (
        name TEXT PRIMARY KEY,
        is_hazardous BOOLEAN,
        diameter_min_km DOUBLE PRECISION,
        diameter_max_km DOUBLE PRECISION,
        approach_date DATE,
        velocity_kph DOUBLE PRECISION,
        miss_distance_km DOUBLE PRECISION
    );
""")

print("Inserting rows into Neon...")
for row in rows:
    neon_cur.execute("""
        INSERT INTO cleaned_asteroids
        (name, is_hazardous, diameter_min_km, diameter_max_km, approach_date, velocity_kph, miss_distance_km)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (name) DO UPDATE SET
            is_hazardous = EXCLUDED.is_hazardous,
            diameter_min_km = EXCLUDED.diameter_min_km,
            diameter_max_km = EXCLUDED.diameter_max_km,
            approach_date = EXCLUDED.approach_date,
            velocity_kph = EXCLUDED.velocity_kph,
            miss_distance_km = EXCLUDED.miss_distance_km;
    """, row)

neon_conn.commit()
print(f"Migration complete. {len(rows)} rows synced to Neon.")

neon_cur.close()
neon_conn.close()