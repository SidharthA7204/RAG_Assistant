import json
from sentence_transformers import SentenceTransformer
from utils.similarity import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

def retrieve_top_chunks(query, top_k=3):
    with open("data/vector_store.json","r",encoding="utf-8") as f:
        store=json.load(f)
        query_embedding=model.encode(query)
        scored_chunks=[]
        for item in store:
            score = cosine_similarity(
            query_embedding,
            item["embedding"]
        )
            scored_chunks.append({
                "text":item["text"],
                "score":score
            })
            scored_chunks.sort(
                key=lambda x:x["score"],
                reverse=True
            )
        return scored_chunks[:top_k]



