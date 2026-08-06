import os
import psycopg2
from sentence_transformers import SentenceTransformer

from backend.app.ingestion.pdf_loader import extract_text_from_pdf
from backend.app.ingestion.text_chunker import chunk_text

# -----------------------------
# Load model only once
# -----------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")


def store_pdf_embeddings(pdf_path):

    conn = psycopg2.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="PUSHKAR9199",
        port="5433"
    )

    cursor = conn.cursor()
    pdf_name = os.path.basename(pdf_path)
    print("\nReading PDF...")

    text = extract_text_from_pdf(pdf_path)

    print("Creating Chunks...")

    chunks = chunk_text(text)

    print(f"Chunks Created : {len(chunks)}")

    print("Generating embeddings...")

    embeddings = model.encode(
    chunks,
    normalize_embeddings=True
)

    print("Saving embeddings...")
    for chunk_number, (chunk, embedding) in enumerate(
        zip(chunks, embeddings),
        start=1
):
        cursor.execute(
        """
        INSERT INTO documents
        (
            pdf_name,
            chunk_number,
            content,
            embedding
        )
        VALUES (%s, %s, %s, %s)
        """,
        (
            pdf_name,
            chunk_number,
            chunk,
            embedding.tolist()
        )
    )

    conn.commit()
    print("Rows inserted:", cursor.rowcount)
    cursor.execute("SELECT COUNT(*) FROM documents")
    print("Rows in table after commit:", cursor.fetchone()[0])
    cursor.close()
    conn.close()

    print("===================================")
    print("PDF Indexed Successfully")
    print(f"Chunks Stored : {len(chunks)}")
    print("===================================")

    return len(chunks)


if __name__ == "__main__":

    pdf_path = "backend/data/sample.pdf"

    store_pdf_embeddings(pdf_path)