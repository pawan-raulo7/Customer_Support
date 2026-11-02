from typing import Any, List, Dict
import numpy as np

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
except ImportError:
    SentenceTransformer = None

from config import SENTENCE_TRANSFORMER_MODEL

class ProductEmbedder:
    """
    Utility to generate embeddings for product descriptions or queries.
    Used for semantic search or RAG functionality.
    """
    def __init__(self, model_name: str = SENTENCE_TRANSFORMER_MODEL):
        if SentenceTransformer is None:
            raise ImportError(
                "sentence-transformers is not installed. "
                "Install it with 'pip install sentence-transformers'."
            )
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
        dot_product = float(np.dot(emb1, emb2))
        norm1 = float(np.linalg.norm(emb1))
        norm2 = float(np.linalg.norm(emb2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot_product / (norm1 * norm2)

    def find_best_match(self, query: str, document_list: List[str]) -> Dict[str, Any]:
        """
        Find the most semantically similar document in a list.
        """
        query_emb = self.get_embedding(query)
        doc_embs = self.model.encode(document_list)
        
        similarities = [self.compute_similarity(query_emb, d_emb) for d_emb in doc_embs]
        best_idx = int(np.argmax(similarities))
        
        return {
            "best_match": document_list[best_idx],
            "score": float(similarities[best_idx]),
            "index": best_idx
        }
