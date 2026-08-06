import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="postgres",
    password="PUSHKAR9199",
    port="5433"
)

cursor = conn.cursor()

cursor.execute("""
ALTER TABLE documents
ADD COLUMN IF NOT EXISTS filename TEXT;
""")

conn.commit()

print("filename column added successfully.")

cursor.close()
conn.close()