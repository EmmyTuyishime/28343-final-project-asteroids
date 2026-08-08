import pandas as pd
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

asteroids_df= pd.read_sql("SELECT * FROM cleaned_asteroids", conn)
conn.close()

print("========= SHAPE=========")
print("Rows:", asteroids_df.shape[0])
print("Columns:", asteroids_df.shape[1])

print("\n========= DATA TYPES ==========")
print(asteroids_df.dtypes)

print("\n========== MISSING VALUES ===========")
print(asteroids_df.isnull().sum())

print("\n========== DUPLICATE ROWS ===========")
print("Duplicates found:", asteroids_df.duplicated().sum())

print("\n========== NUMBER COLUMNS SUMMARY ===========")
print(asteroids_df[["diameter_min_km",  "diameter_max_km", "velocity_kph", "miss_distance_km"]].describe())

print("\n========== HAZARDOUS COUNT ===========")
print(asteroids_df["is_hazardous"].value_counts())

print("\n========== COMPARISON: Diameter VS Hazardous ===========")
print(asteroids_df.groupby("is_hazardous")["diameter_max_km"].mean())