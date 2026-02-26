import os
import sys
import json

# allow utils import
sys.path.append(os.path.abspath(".."))

from utils.chunker import chunk_text
from sentence_transformers import SentenceTransformer


# ✅ Load local embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# ✅ Load documents
with open("../data/docs.json", "r", encoding="utf-8") as f:
    docs = json.load(f)

vector_store = []

print("Generating embeddings...\n")


# ✅ Create embeddings locally
for doc in docs:
    chunks = chunk_text(doc["content"])

    for chunk in chunks:
        embedding = model.encode(chunk).tolist()

        vector_store.append({
            "text": chunk,
            "embedding": embedding
        })


# ✅ Save vector database
with open("../data/vector_store.json", "w", encoding="utf-8") as f:
    json.dump(vector_store, f, indent=2)

print("\n✅ vector_store.json created successfully!")