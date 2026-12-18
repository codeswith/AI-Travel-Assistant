import os
import requests
from pathlib import Path

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

COLLECTION_NAME = "travel_knowledge"
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


# ============================================================
# LOAD EMBEDDING MODEL
# ============================================================

print("\nLoading embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded.")


# ============================================================
# CONNECT TO QDRANT
# ============================================================

print("\nConnecting to Qdrant...")

try:
    qdrant = QdrantClient(url=QDRANT_URL)
    collections = {
        collection.name
        for collection in qdrant.get_collections().collections
    }
except Exception as exc:
    raise RuntimeError(
        f"Could not connect to Qdrant at {QDRANT_URL}. "
        "Start Qdrant locally on port 6333 and retry."
    ) from exc

if COLLECTION_NAME not in collections:
    raise RuntimeError(
        f"Collection '{COLLECTION_NAME}' does not exist. "
        "Run scripts/ingest.py first."
    )

print("Qdrant connected.")


# ============================================================
# ASK QUESTION
# ============================================================

question = input("\nAsk a travel question: ").strip()

if not question:
    raise ValueError("Question cannot be empty")

print("\nQuestion:")
print(question)


# ============================================================
# CREATE QUESTION EMBEDDING
# ============================================================

print("\nCreating query embedding...")

query_embedding = embedding_model.encode(
    question,
    normalize_embeddings=True,
).tolist()

print("Query embedding created.")


# ============================================================
# SEARCH QDRANT
# ============================================================

print("\nSearching the travel knowledge base...")

search_result = qdrant.query_points(
    collection_name=COLLECTION_NAME,
    query=query_embedding,
    limit=5,
)

points = search_result.points

print(f"Retrieved {len(points)} relevant chunks.")


# ============================================================
# BUILD CONTEXT
# ============================================================

context_parts = []

for i, point in enumerate(points):
    payload = point.payload or {}
    text = payload.get("text", "")
    source = payload.get("source", "Travel guide")

    if text:
        context_parts.append(f"[Source {i + 1}: {source}]\n{text}")

context = "\n\n".join(context_parts)

if not context:
    print("No relevant text was found in the travel knowledge base.")
    raise SystemExit(0)


# ============================================================
# CREATE RAG PROMPT
# ============================================================

prompt = f"""
You are TravelRAG, a travel assistant that answers questions from travel guides.

Answer the user's question using ONLY the information provided in the context below.
Do not invent facts, destinations, prices, schedules, or requirements.
If the answer is not available in the context, say that the information is not available in the travel knowledge base.
Keep the answer clear and useful.

CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""


# ============================================================
# OLLAMA INFERENCE
# ============================================================

print("\n================================")
print(f"Generating answer with Ollama ({OLLAMA_MODEL})...")
print("================================")

payload = {
    "model": OLLAMA_MODEL,
    "messages": [
        {"role": "system", "content": "You are a factual travel assistant."},
        {"role": "user", "content": prompt},
    ],
    "stream": False,
    "options": {"temperature": 0.2},
}

try:
    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json=payload,
        timeout=180,
    )
except requests.RequestException as exc:
    raise RuntimeError(
        f"Ollama connection error: {exc}. "
        "Start Ollama Desktop or run 'ollama serve'."
    ) from exc

print("\nOllama HTTP Status:")
print(response.status_code)

if response.status_code != 200:
    print("\nOllama API Error")
    print("Status:", response.status_code)
    print("Response:", response.text)
    raise SystemExit(1)

try:
    data = response.json()
except ValueError:
    print("\nOllama returned non-JSON response:")
    print(response.text)
    raise SystemExit(1)

answer = (data.get("message") or {}).get("content")

if not answer:
    print("\nCould not extract an answer from the Ollama response.")
    print("\nComplete Ollama response:")
    print(data)
    raise SystemExit(1)

print("\n================================")
print("           TRAVEL RAG")
print("================================")
print(answer.strip())
print("================================")