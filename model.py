import pandas as pd
import os
import psycopg2
from dotenv import load_dotenv
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix

load_dotenv()

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_POST")

conn = psycopg2.connect (
    dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT
)

asteroids_df = pd.read_sql("SELECT * FROM cleaned_asteroids", conn)
conn.close()

X = asteroids_df[["diameter_min_km", "diameter_max_km", "velocity_kph", "miss_distance_km"]]
y = asteroids_df["is_hazardous"]

X_train, X_test, y_train, y_test = train_test_split (
    X, y, test_size=0.2, random_state=42
)

print("Training rows: ", len(X_train))
print("Testing rows: ", len(X_test))

log_model = LogisticRegression(max_iter=1000)
log_model.fit(X_train, y_train)
log_predictions = log_model.predict(X_test)

print("\n============= LOGISTIC REGRESSION =============")
print("Accuracy: ", accuracy_score(y_test, log_predictions))
print("Precision: ", precision_score(y_test, log_predictions))
print("Recall: ", recall_score(y_test, log_predictions))
print("Confusion Matrix: ", confusion_matrix(y_test, log_predictions))

forest_model = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42)
forest_model.fit(X_train, y_train)
forest_predictions = forest_model.predict(X_test)

print("\n============= RANDOM FOREST ================")
print("Accuracy: ", accuracy_score(y_test, forest_predictions))
print("Precision: ", precision_score(y_test, forest_predictions))
print("Recall: ", recall_score(y_test, forest_predictions))
print("Confusion Matrix: ", confusion_matrix(y_test, forest_predictions))

train_predictions = forest_model.predict(X_train)
print("\n============= OVERFITTING CHECK (Random Forest) ==========")
print("Train Accuracy: ", accuracy_score(y_train, train_predictions))
print("Test Accuracy: ", accuracy_score(y_test, forest_predictions))