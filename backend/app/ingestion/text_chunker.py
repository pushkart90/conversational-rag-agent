def chunk_text(text, chunk_size=500):
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]
        chunks.append(chunk)

    return chunks


if __name__ == "__main__":

    pdf_path = "backend/data/sample.pdf"

    extracted_text = extract_text_from_pdf(pdf_path)

    chunks = chunk_text(extracted_text)

    print(f"Total Chunks Created: {len(chunks)}")

    for index, chunk in enumerate(chunks):
        print(f"\n----- Chunk {index+1} -----")
        print(chunk)