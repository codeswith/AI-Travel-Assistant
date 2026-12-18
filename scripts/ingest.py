from pathlib import Path

from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance


# -----------------------------
# Configuration
# -----------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
PDF_PATHS = sorted(DATA_DIR.glob("*.pdf"))
COLLECTION_NAME = "travel_knowledge"
QDRANT_URL = "http://localhost:6333"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# -----------------------------
# 1. Read PDF
# -----------------------------

if not PDF_PATHS:
    raise FileNotFoundError(f"No PDF travel guides found in: {DATA_DIR}")

print("Reading PDF travel guides...")

chunks = []
chunk_sources = []

for pdf_path in PDF_PATHS:
    reader = PdfReader(pdf_path)
    full_text = ""

    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            full_text += f"\n{text}\n"

    full_text = full_text.strip()
    if not full_text:
        print(f"Warning: no readable text found in {pdf_path.name}; skipped.")
        continue

    start = 0
    while start < len(full_text):
        end = min(start + CHUNK_SIZE, len(full_text))
        chunk = full_text[start:end].strip()

        if chunk:
            chunks.append(chunk)
            chunk_sources.append({
                "source": pdf_path.name,
                "text": chunk,
            })

        if end == len(full_text):
            break

        start += CHUNK_SIZE - CHUNK_OVERLAP

    print(f"Read {pdf_path.name}: {len(reader.pages)} pages")

if not chunks:
    raise ValueError("No readable text could be extracted from the PDF travel guides")

print(f"Total chunks: {len(chunks)}")


# -----------------------------
# 2. Load embedding model
# -----------------------------

print("\nLoading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded.")


# -----------------------------
# 3. Create embeddings
# -----------------------------

print("\nCreating embeddings...")

embeddings = model.encode(chunks, show_progress_bar=True, normalize_embeddings=True)

print(f"Embedding dimension: {len(embeddings[0])}")


# -----------------------------
# 4. Connect to Qdrant
# -----------------------------

print("\nConnecting to Qdrant...")

try:
    client = QdrantClient(url=QDRANT_URL)
    client.get_collections()
except Exception as exc:
    raise RuntimeError(
        f"Could not connect to Qdrant at {QDRANT_URL}. "
        "Start Qdrant locally on port 6333 and retry."
    ) from exc

print("Connected to Qdrant.")


# -----------------------------
# 5. Replace collection
# -----------------------------

print("\nPreparing collection...")

existing_collections = {
    collection.name
    for collection in client.get_collections().collections
}

if COLLECTION_NAME in existing_collections:
    client.delete_collection(collection_name=COLLECTION_NAME)

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(
        size=len(embeddings[0]),
        distance=Distance.COSINE,
    ),
)

print(f"Collection '{COLLECTION_NAME}' created.")


# -----------------------------
# 6. Upload vectors
# -----------------------------

print("\nUploading vectors to Qdrant...")

points = [
    PointStruct(
        id=i,
        vector=embedding.tolist(),
        payload={
            "text": chunk_source["text"],
            "source": chunk_source["source"],
            "chunk_id": i,
        },
    )
    for i, (embedding, chunk_source) in enumerate(zip(embeddings, chunk_sources))
]

client.upsert(
    collection_name=COLLECTION_NAME,
    points=points,
)

print("\n================================")
print("INGESTION COMPLETED SUCCESSFULLY")
print("================================")
print(f"Collection: {COLLECTION_NAME}")
print(f"Chunks uploaded: {len(points)}")