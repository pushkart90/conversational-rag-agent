import psycopg2
from sentence_transformers import SentenceTransformer

# -------------------------------
# PostgreSQL Connection
# -------------------------------

conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="postgres",
    password="PUSHKAR9199",
    port="5433"
)

cursor = conn.cursor()

# -------------------------------
# Load Embedding Model
# -------------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")

print("=" * 60)
print("Semantic Search Started")
print("=" * 60)

# -------------------------------
# Ask User Query
# -------------------------------

query = input("\nEnter your question: ")

query_embedding = model.encode(query).tolist()

# -------------------------------
# Search Similar Chunks
# -------------------------------

cursor.execute(
    """
    SELECT
        id,
        content,
        embedding <=> %s::vector AS distance
    FROM documents
    ORDER BY embedding <=> %s::vector
    LIMIT 3;
    """,
    (query_embedding, query_embedding)
)

results = cursor.fetchall()

print("\n")
print("=" * 60)
print("Top Matching Chunks")
print("=" * 60)

for row in results:
    print(f"\nID       : {row[0]}")
    print(f"Distance : {row[2]:.4f}")
    print(f"Content  :\n{row[1]}")

cursor.close()
conn.close()