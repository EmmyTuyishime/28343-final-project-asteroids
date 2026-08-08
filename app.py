import os
import re
import logging
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import psycopg2
from google import genai

# ---- Setup ----
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

NEON_DATABASE_URL = os.getenv("NEON_DATABASE_URL")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not NEON_DATABASE_URL or not GEMINI_API_KEY:
    raise RuntimeError("Missing NEON_DATABASE_URL or GEMINI_API_KEY in .env")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)
GEMINI_MODEL = "gemini-flash-lite-latest"  # confirmed working with this API key

app = Flask(__name__)


def get_connection():
    """Open a fresh connection to Neon Postgres."""
    return psycopg2.connect(NEON_DATABASE_URL)


def test_connection():
    """Quick sanity check — confirms Neon is reachable and table exists."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM cleaned_asteroids;")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        logger.info(f"Connected to Neon successfully. Row count: {count}")
        return True
    except Exception as e:
        logger.error(f"Neon connection failed: {e}")
        return False


# =========================================================
# STEP 1: Tell Gemini what our database table looks like
# =========================================================
TABLE_DESCRIPTION = """
Table name: cleaned_asteroids

Columns:
- name (text)             -> the asteroid's name
- is_hazardous (boolean)  -> True if NASA marked it as potentially dangerous
- diameter_min_km (number)-> smallest estimated size in kilometers
- diameter_max_km (number)-> largest estimated size in kilometers
- approach_date (date)    -> date it passed closest to Earth
- velocity_kph (number)   -> how fast it was moving, in km/h
- miss_distance_km (number)-> how far it was from Earth at closest point
"""


# =========================================================
# STEP 2: Turn the user's English question into SQL
# =========================================================
def ask_gemini_for_sql(user_question):
    """
    Takes a plain English question, like:
        "Which asteroids are hazardous?"
    and asks Gemini to turn it into a SQL query, like:
        SELECT name FROM cleaned_asteroids WHERE is_hazardous = TRUE;
    """
    instructions = f"""
You are a SQL generator for a PostgreSQL database.

Here is the table you can use:
{TABLE_DESCRIPTION}

Rules you must follow:
1. Only write SELECT queries. Never write INSERT, UPDATE, DELETE, DROP, or ALTER.
2. Only reply with the raw SQL. No explanations, no markdown formatting.
3. Only use the table and columns listed above.
4. If the question cannot be answered using this table, reply exactly: INVALID_QUERY

The user's question is: "{user_question}"

Write the SQL query:
"""

    gemini_reply = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=instructions
    )

    sql_query = gemini_reply.text.strip()
    sql_query = re.sub(r"^```sql\s*|\s*```$", "", sql_query, flags=re.IGNORECASE).strip()

    return sql_query


# =========================================================
# STEP 3: Double-check the SQL is actually safe before running it
# =========================================================
def sql_is_safe(sql_query):
    """
    Our security guard. We never fully trust the AI's output,
    even though we told it to only write SELECT statements.
    """
    query_without_semicolon = sql_query.strip().rstrip(";")
    query_upper = query_without_semicolon.upper()

    if not query_upper.startswith("SELECT"):
        return False

    dangerous_words = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE"]
    for word in dangerous_words:
        if word in query_upper:
            return False

    return True


# =========================================================
# STEP 4: Actually run the SQL against the Neon database
# =========================================================
def run_sql_query(sql_query):
    """
    Runs the SQL query against our Neon Postgres database
    and returns the column names + the actual result rows.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(sql_query)

    column_names = [description[0] for description in cursor.description]
    result_rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return column_names, result_rows

# =========================================================
# STEP 5: The web routes — what the browser actually talks to
# =========================================================

@app.route("/")
def home():
    """Shows the main page with the question box."""
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    """
    This is what the browser calls when the user submits a question.
    It ties together everything we built:
    1. Get the question from the request
    2. Ask Gemini to turn it into SQL
    3. Check the SQL is safe
    4. Run it and return the results as JSON
    """
    data = request.get_json()
    user_question = data.get("question", "").strip()

    if not user_question:
        return jsonify({"error": "Please type a question."}), 400

    logger.info(f"User asked: {user_question}")

    # Step A: turn the question into SQL
    sql_query = ask_gemini_for_sql(user_question)
    logger.info(f"Gemini generated SQL: {sql_query}")

    if sql_query == "INVALID_QUERY":
        return jsonify({"error": "Sorry, that question can't be answered with this data."}), 400

    # Step B: safety check before running anything
    if not sql_is_safe(sql_query):
        logger.warning(f"Blocked unsafe SQL: {sql_query}")
        return jsonify({"error": "That query was blocked for safety reasons."}), 400

    # Step C: run it and return results
    try:
        columns, rows = run_sql_query(sql_query)
        return jsonify({
            "sql": sql_query,
            "columns": columns,
            "rows": rows
        })
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        return jsonify({"error": f"Query failed to run: {str(e)}"}), 500


if __name__ == "__main__":
    test_connection()
    app.run(debug=True, port=5000)