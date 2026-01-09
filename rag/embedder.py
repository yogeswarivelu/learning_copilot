# rag/embedder.py

import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from ingestion.chunker import chunk_text


# -----------------------------
# 1. Load processed JSON data
# -----------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "data_structures_docs.json"
)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    documents = json.load(f)

print(f"Loaded {len(documents)} pages from processed data")


# ---------------------------------
# 2. Chunk text while keeping metadata
# ---------------------------------

chunked_docs = []

for doc in documents:
    text = doc["text"]
    metadata = doc["metadata"]

    chunks = chunk_text(text)

    for chunk in chunks:
        chunked_docs.append({
            "text": chunk,
            "metadata": metadata
        })

print(f"Total chunks created: {len(chunked_docs)}")


# -----------------------------
# 3. Load embedding model
# -----------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------
# 4. Generate embeddings
# -----------------------------

texts = [doc["text"] for doc in chunked_docs]

print("Generating embeddings...")
embeddings = model.encode(texts, show_progress_bar=True)

embeddings = np.array(embeddings).astype("float32")
embedding_dim = embeddings.shape[1]

print("Embedding dimension:", embedding_dim)


# -----------------------------
# 5. Store embeddings in FAISS
# -----------------------------

index = faiss.IndexFlatL2(embedding_dim)
index.add(embeddings)

print("FAISS index created with", index.ntotal, "vectors")


# -----------------------------
# 6. Retriever function (RAG)
# -----------------------------

def retrieve(query, top_k=5):
    """
    Retrieve top_k relevant chunks for a query.

    Args:
        query (str): User question
        top_k (int): Number of results

    Returns:
        List[dict]: Retrieved chunks with metadata
    """
    query_embedding = model.encode([query]).astype("float32")
    distances, indices = index.search(query_embedding, top_k)

    results = []
    for idx in indices[0]:
        results.append(chunked_docs[idx])

    return results


# -----------------------------
# 7. Test retrieval (IMPORTANT)
# -----------------------------

if __name__ == "__main__":
    query = "What is a stack data structure?"

    results = retrieve(query, top_k=5)

    print("\nTop Retrieved Chunks:\n")

    for i, res in enumerate(results, start=1):
        print(f"Result {i}")
        print("Source:", res["metadata"]["source"])
        print("Page:", res["metadata"]["page"])
        print(res["text"][:200])
        print("-" * 60)
