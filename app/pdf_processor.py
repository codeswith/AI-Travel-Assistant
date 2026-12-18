from pathlib import Path

import fitz


def extract_text_from_pdf(pdf_path):
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    pages = []

    with fitz.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text()

            if text.strip():
                pages.append({
                    "text": text,
                    "page": page_number,
                    "source": str(pdf_path),
                })

    return pages