from typing import List
import torch
from sentence_transformers import SentenceTransformer
from langchain_core.embeddings import Embeddings

from config.settings import settings


# ❌ COMMENTED OUT: BertModel embedding provider disabled for now
# This was loading BAAI/bge-large-en-v1.5 which was slow
# Uncomment to re-enable embeddings
"""
class HuggingFaceEmbeddingProvider(Embeddings):
    '''
    LangChain-compatible HuggingFace embedding provider
    '''

    def __init__(self):
        self.device = settings.EMBEDDING_DEVICE
        self.model = SentenceTransformer(
            settings.EMBEDDING_MODEL_NAME,
            device=self.device
        )

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embeddings = self.model.encode(
            texts,
            batch_size=settings.EMBEDDING_BATCH_SIZE,
            convert_to_numpy=True,
            normalize_embeddings=settings.NORMALIZE_EMBEDDINGS,
            show_progress_bar=True,
        )
        return embeddings.tolist()

    def embed_query(self, text: str) -> List[float]:
        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=settings.NORMALIZE_EMBEDDINGS,
        )
        return embedding.tolist()
"""

# Stub for backward compatibility
class HuggingFaceEmbeddingProvider(Embeddings):
    """Stub - embedding provider disabled"""
    def __init__(self):
        pass
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        # Return empty embeddings
        return [[] for _ in texts]
    
    def embed_query(self, text: str) -> List[float]:
        # Return empty embedding
        return []
