from pathlib import Path
from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
PDF_PATHS = sorted(DATA_DIR.glob("*.pdf"))
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

if not PDF_PATHS:
    raise FileNotFoundError(f"No PDF travel guides found in: {DATA_DIR}")

PDF_PATH = PDF_PATHS[0]
reader = PdfReader(PDF_PATH)
full_text = "\n".join((page.extract_text() or "").strip() for page in reader.pages)
full_text = full_text.strip()

if not full_text:
    raise ValueError(f"No readable text found in {PDF_PATH.name}")

chunks = []
start = 0

while start < len(full_text):
    end = min(start + CHUNK_SIZE, len(full_text))
    chunk = full_text[start:end].strip()
    if chunk:
        chunks.append(chunk)

    if end == len(full_text):
        break

    start += CHUNK_SIZE - CHUNK_OVERLAP

print(f"PDF: {PDF_PATH.name}")
print(f"Total characters: {len(full_text)}")
print(f"Total chunks: {len(chunks)}")

if chunks:
    print("\n--- First Chunk ---")
    print(chunks[0])

if len(chunks) > 1:
    print("\n--- Second Chunk ---")
    print(chunks[1])