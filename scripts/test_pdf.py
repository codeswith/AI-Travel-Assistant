from pathlib import Path

from pypdf import PdfReader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
PDF_PATHS = sorted(DATA_DIR.glob("*.pdf"))

if not PDF_PATHS:
    raise FileNotFoundError(f"No PDF travel guides found in: {DATA_DIR}")

for pdf_path in PDF_PATHS:
    reader = PdfReader(pdf_path)
    print(f"\nPDF: {pdf_path.name}")
    print(f"Number of pages: {len(reader.pages)}")

    for i, page in enumerate(reader.pages[:2], start=1):
        text = page.extract_text() or ""
        print(f"\n--- Page {i} ---")
        print(text[:1000])