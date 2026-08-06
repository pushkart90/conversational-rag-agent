import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="postgres",
    password="PUSHKAR9199",
    port="5433"
)

print("Database Connected Successfully")

conn.close()