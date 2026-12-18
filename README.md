
# 🧭 TravelRAG

### AI-Powered Travel Assistant using RAG

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![AI](https://img.shields.io/badge/AI-RAG-purple)
![Vector DB](https://img.shields.io/badge/Vector%20DB-Qdrant-red)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black?logo=ollama)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow)

---


**TravelRAG** is an AI-powered travel information system built with **Retrieval-Augmented Generation (RAG)**.

It retrieves relevant information from one or more travel guide PDFs using **semantic search and Qdrant Vector Database**, then uses a local Ollama LLM to generate context-aware answers. Add or replace PDFs in `data/` to change the knowledge base.

## Project structure

```text
travel-rag/
├── app/
├── data/
│   └── Your travel guide PDFs
├── scripts/
│   ├── test_pdf.py
│   ├── chunk_pdf.py
│   ├── ingest.py
│   ├── query.py
│   └── check_ollama.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## RAG Workflow

1. Place one or more travel guide PDFs in `data/`.
2. Extract text from the PDFs.
3. Split the documents into overlapping chunks.
4. Generate embeddings using `all-MiniLM-L6-v2`.
5. Store embeddings in the `travel_knowledge` Qdrant collection.
6. Convert the user's question into an embedding.
7. Retrieve relevant document chunks.
8. Pass the retrieved context to the local Ollama model.

## Example Queries

```text
What are the best places to visit?
What is the best time of year to travel?
How can I plan a 3-day itinerary?
What are the major tourist attractions?
```

## Setup

```powershell
cd travel_rag
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
hf download bartowski/Llama-3.2-3B-Instruct-GGUF Llama-3.2-3B-Instruct-Q4_K_M.gguf --local-dir models
ollama create travel-rag-llama3.2 -f models/Modelfile
```

The model file is about 2 GB and is intentionally excluded from Git. Start Ollama Desktop or run `ollama serve`. Start Qdrant on port `6333`, then run:

```powershell
python scripts/test_pdf.py
python scripts/ingest.py
python scripts/check_ollama.py
python scripts/query.py
```

The Sikkim PDF already included in `data/` is one example source. It can be retained or replaced with guides for other destinations.

⭐ **TravelRAG — making travel information available through an extensible local RAG agent.**
