# rag/retriever.py
from rag.embedder import retrieve

def retrieve_relevant_chunks(query, k=5):
    """
    Wrapper function for compatibility with quiz_agent
    """
    results = retrieve(query, top_k=k)
    
    # Convert to Chunk objects expected by quiz_agent
    class Chunk:
        def __init__(self, text, metadata=None):
            self.text = text
            self.metadata = metadata or {}
    
    chunks = []
    for result in results:
        chunk = Chunk(
            text=result.get("text", ""),
            metadata=result.get("metadata", {})
        )
        chunks.append(chunk)
    
    return chunks