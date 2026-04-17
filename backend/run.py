from config.settings import settings
from ingestion.loaders import load_documents_from_dir
from ingestion.chunkers import recursive_chunking
from vectorstore.faiss_store import FAISSVectorStore


def main():
    # print("Loading documents...")
    # docs = load_documents_from_dir(settings.RAW_DOCS_DIR)
    # print(f"Loaded {len(docs)} documents")

    # print("Chunking documents...")
    # chunks = recursive_chunking(
    #     documents=docs,
    #     chunk_size=settings.CHUNK_SIZE,
    #     chunk_overlap=settings.CHUNK_OVERLAP,
    # )
    # print(f"Generated {len(chunks)} chunks")

    # print("Building FAISS vector store...")
    # store = FAISSVectorStore()
    # store.build(chunks)
    # store.save()

    # print("Vector store built and saved successfully.")
    pass


if __name__ == "__main__":
    main()
