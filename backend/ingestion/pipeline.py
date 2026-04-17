from typing import List

from langchain_core.documents import Document

from config.settings import settings
from ingestion.loaders import load_documents_from_dir
from ingestion.chunkers import (
    fixed_chunking,
    recursive_chunking,
)
from vectorstore.faiss_store import FAISSVectorStore
from vectorstore.chroma_store import ChromaVectorStore


class IngestionPipeline:
    def __init__(self):
        self.chunking_strategy = settings.CHUNKING_STRATEGY
        self.vectorstore_type = settings.VECTORSTORE_TYPE

    def _chunk_documents(self, docs: List[Document]) -> List[Document]:
        if self.chunking_strategy == "fixed":
            return fixed_chunking(
                docs,
                settings.CHUNK_SIZE,
                settings.CHUNK_OVERLAP,
            )

        if self.chunking_strategy == "recursive":
            return recursive_chunking(
                docs,
                settings.CHUNK_SIZE,
                settings.CHUNK_OVERLAP,
            )

        raise ValueError(
            f"Unsupported chunking strategy: {self.chunking_strategy}"
        )

    def _get_vectorstore(self):
        if self.vectorstore_type == "faiss":
            return FAISSVectorStore()

        if self.vectorstore_type == "chroma":
            return ChromaVectorStore()

        raise ValueError(
            f"Unsupported vectorstore type: {self.vectorstore_type}"
        )

    def run(self) -> None:
        # 1. Load documents
        documents = load_documents_from_dir(settings.RAW_DOCS_DIR)
        if not documents:
            raise ValueError("No documents found for ingestion.")

        # 2. Chunk documents
        chunks = self._chunk_documents(documents)

        # 3. Build vector store
        store = self._get_vectorstore()

        if self.vectorstore_type == "faiss":
            store.build(chunks)
            store.save()
        else:
            store.add_documents(chunks)
