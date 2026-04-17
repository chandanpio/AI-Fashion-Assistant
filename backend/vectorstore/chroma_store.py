from typing import List
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma

from embeddings.hf_embeddings import HuggingFaceEmbeddingProvider
from config.settings import settings


class ChromaVectorStore:
    def __init__(self):
        self.embedding_provider = HuggingFaceEmbeddingProvider()
        self.persist_dir = settings.VECTORSTORE_DIR / "chroma"
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        self.db = Chroma(
            collection_name="rag_docs",
            embedding_function=self.embedding_provider,
            persist_directory=str(self.persist_dir),
        )

    def add_documents(self, documents: List[Document]):
        self.db.add_documents(documents)
        self.db.persist()

    def as_retriever(self):
        return self.db.as_retriever(
            search_kwargs={"k": settings.TOP_K}
        )
