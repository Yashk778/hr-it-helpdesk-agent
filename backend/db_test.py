
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
print("DB:", os.getenv("POSTGRES_DB"))
print("USER:", os.getenv("POSTGRES_USER"))
print("PASSWORD LOADED:", bool(os.getenv("POSTGRES_PASSWORD")))


DATABASE_URL = (
    f"postgresql://{os.getenv('POSTGRES_USER')}:"
    f"{os.getenv('POSTGRES_PASSWORD')}@localhost:5432/"
    f"{os.getenv('POSTGRES_DB')}"
)

try:
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM employees")
            count = cur.fetchone()[0]

            print(f"Database connected successfully!")
            print(f"Total employees: {count}")

except Exception as e:
    print("Database connection failed:", e)
