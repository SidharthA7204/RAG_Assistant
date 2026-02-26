import sys
import os

# allow imports
sys.path.append(os.path.abspath(".."))

from utils.retriever import retrieve_top_chunks


query = "What is machine learning?"

results = retrieve_top_chunks(query, top_k=3)

print("\nTop Results:\n")

for i, r in enumerate(results, 1):
    print(f"{i}. Score: {r['score']:.4f}")
    print(r["text"])
    print("-" * 50)