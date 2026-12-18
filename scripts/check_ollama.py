import os
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

try:
    response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=15)
except requests.RequestException as exc:
    print(f"Ollama connection error: {exc}")
    print("Start Ollama Desktop or run 'ollama serve'.")
    raise SystemExit(1)

print("Status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    raise SystemExit(1)

models = response.json().get("models", [])
names = {model.get("name") for model in models}
print("Available models:")
for name in sorted(name for name in names if name):
    print(f"- {name}")

model_match = OLLAMA_MODEL in names
if not model_match and ":" not in OLLAMA_MODEL:
    model_match = f"{OLLAMA_MODEL}:latest" in names

if not model_match:
    print(f"\nConfigured model '{OLLAMA_MODEL}' is not installed.")
    print("Run: ollama list")
    raise SystemExit(1)

print(f"\nOllama and model '{OLLAMA_MODEL}' are ready.")
