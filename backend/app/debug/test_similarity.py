from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from backend.app.ingestion.pdf_loader import extract_text_from_pdf
from backend.app.ingestion.text_chunker import chunk_text

PDF_PATH = "backend/data/FULL_CT_PYTHON_NOTES.pdf"

model = SentenceTransformer("all-MiniLM-L6-v2")


text = extract_text_from_pdf(PDF_PATH)

chunks = chunk_text(text)

print("=" * 60)
print("Total Chunks:", len(chunks))
print("=" * 60)

query = input("\nQuestion : ")

query_embedding = model.encode(
    query,
    normalize_embeddings=True
)

chunk_embeddings = model.encode(
    chunks,
    normalize_embeddings=True
)

scores = cosine_similarity(
    [query_embedding],
    chunk_embeddings
)[0]

top = sorted(
    enumerate(scores),
    key=lambda x: x[1],
    reverse=True
)[:5]

print("\nTop Results\n")

for rank, (idx, score) in enumerate(top, start=1):

    print("=" * 60)
    print("Rank :", rank)
    print("Chunk :", idx + 1)
    print("Similarity :", round(float(score), 4))
    print("-" * 60)
    print(chunks[idx][:500])