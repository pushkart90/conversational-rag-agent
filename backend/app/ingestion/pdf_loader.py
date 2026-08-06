from pypdf import PdfReader


def extract_text_from_pdf(pdf_path):
    """
    Read a PDF file and extract all text.
    """

    reader = PdfReader(pdf_path)

    full_text = ""

    for page in reader.pages:
        text = page.extract_text()

        if text:
            full_text += text + "\n"

    return full_text


if __name__ == "__main__":
    pdf_path = "backend/data/sample.pdf"
    extracted_text = extract_text_from_pdf(pdf_path)
    print("\n===== PDF CONTENT =====\n")
    print(extracted_text[:3000])