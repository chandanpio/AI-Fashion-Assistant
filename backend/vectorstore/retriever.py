from config.settings import settings
from vectorstore.faiss_store import FAISSVectorStore
from vectorstore.chroma_store import ChromaVectorStore


def get_retriever():
    if settings.VECTORSTORE_TYPE == "faiss":
        store = FAISSVectorStore()
        store.load()
        return store.as_retriever()

    elif settings.VECTORSTORE_TYPE == "chroma":
        store = ChromaVectorStore()
        return store.as_retriever()

    else:
        raise ValueError(
            f"Unsupported vector store: {settings.VECTORSTORE_TYPE}"
        )
