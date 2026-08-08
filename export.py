import pandas as pd
import os
import psycopg2
from dotenv import load_dotenv
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

conn = psycopg2.connect(
    dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT
)

asteroids_df = pd.read_sql("SELECT * FROM cleaned_asteroids", conn)
conn.close()

X = asteroids_df[["diameter_min_km", "diameter_max_km", "velocity_kph", "miss_distance_km"]]
y = asteroids_df["is_hazardous"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

forest_model = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42)
forest_model.fit(X_train, y_train)

asteroids_df["predicted_hazardous"] = forest_model.predict(X)

asteroids_df["in_test_set"] = asteroids_df.index.isin(X_test.index)

asteroids_df.to_csv("asteroids_for_tableau.csv", index=False)

print("Exported", len(asteroids_df), "rows to asteroids_for_tableau.csv")
print(asteroids_df[["name", "is_hazardous", "predicted_hazardous", "in_test_set"]].head())
