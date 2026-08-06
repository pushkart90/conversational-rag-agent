import psycopg2
from sentence_transformers import SentenceTransformer

# ==========================================================
# Load Embedding Model (Load only once)
# ==========================================================

model = SentenceTransformer("all-MiniLM-L6-v2")


# ==========================================================
# Database Connection
# ==========================================================

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="PUSHKAR9199",
        port="5433"
    )


# ==========================================================
# Retrieve Chunks
# ==========================================================

def retrieve_chunks(user_query):

    query_embedding = model.encode(
        user_query,
        normalize_embeddings=True
    ).tolist()

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            """
            SELECT
                pdf_name,
                chunk_number,
                content,
                1 - (embedding <=> %s::vector) AS similarity
            FROM documents
            ORDER BY embedding <=> %s::vector
            LIMIT 3;
            """,
            (str(query_embedding), str(query_embedding))
        )

        results = cursor.fetchall()

        return results

    finally:

        cursor.close()
        conn.close()


# ==========================================================
# Command Line Testing
# ==========================================================

if __name__ == "__main__":

    while True:

        question = input("\nAsk Question (type exit): ").strip()

        if question.lower() == "exit":
            break

        results = retrieve_chunks(question)

        if not results:
            print("\nNo matching chunks found.\n")
            continue

        print("\nRetrieved Chunks\n")

        for index, row in enumerate(results, start=1):

            pdf_name, chunk_number, content, similarity = row

            print("=" * 60)
            print(f"Result #{index}")
            print(f"PDF        : {pdf_name}")
            print(f"Chunk      : {chunk_number}")
            print(f"Similarity : {similarity * 100:.2f}%")
            print("-" * 60)
            print(content)
            print()