from sentence_transformers import SentenceTransformer
import numpy as np
from config import SENTENCE_TRANSFORMER_MODEL

class ProductEmbedder:
    """
    Utility to generate embeddings for product descriptions or queries.
    Used for semantic search or RAG functionality.
    """
    def __init__(self, model_name=SENTENCE_TRANSFORMER_MODEL):
        self.model = SentenceTransformer(model_name)

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single string.
        """
        return self.model.encode(text)

    def compute_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings.
        """
        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        return dot_product / (norm1 * norm2)

    def find_best_match(self, query: str, document_list: list) -> dict:
        """
        Find the most semantically similar document in a list.
        """
        query_emb = self.get_embedding(query)
        doc_embs = self.model.encode(document_list)
        
        similarities = [self.compute_similarity(query_emb, d_emb) for d_emb in doc_embs]
        best_idx = np.argmax(similarities)
        
        return {
            "best_match": document_list[best_idx],
            "score": float(similarities[best_idx]),
            "index": int(best_idx)
        }
