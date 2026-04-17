from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS

from embeddings.hf_embeddings import HuggingFaceEmbeddingProvider
from config.settings import settings


class FAISSVectorStore:
    def __init__(self):
        self.embedding_provider = HuggingFaceEmbeddingProvider()
        self.store_path = settings.VECTORSTORE_DIR / "faiss"
        self.store_path.mkdir(parents=True, exist_ok=True)
        self.db: FAISS | None = None

    def build(self, documents: List[Document]):
        self.db = FAISS.from_documents(
            documents,
            embedding=self.embedding_provider,
        )

    def save(self):
        if self.db is None:
            raise ValueError("Vector store is empty.")
        self.db.save_local(str(self.store_path))

    def load(self):
        self.db = FAISS.load_local(
            str(self.store_path),
            embeddings=self.embedding_provider,
            allow_dangerous_deserialization=True,
        )

    def as_retriever(self):
        if self.db is None:
            raise ValueError("Vector store not loaded.")
        return self.db.as_retriever(
            search_kwargs={"k": settings.TOP_K}
        )
