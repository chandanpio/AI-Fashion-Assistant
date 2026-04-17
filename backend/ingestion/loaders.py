from pathlib import Path
from typing import List
from config.settings import SUPPORTED_EXTENSIONS

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)


def load_document(file_path: Path) -> List[Document]:
    ext = file_path.suffix.lower()

    if ext == ".pdf":
        loader = PyPDFLoader(str(file_path))
    elif ext == ".docx":
        loader = Docx2txtLoader(str(file_path))
    elif ext in {".md", ".txt"}:
        loader = TextLoader(str(file_path), encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    docs = loader.load()

    # enrich metadata
    for doc in docs:
        doc.metadata["source"] = file_path.name
        doc.metadata["file_path"] = str(file_path)

    return docs


def load_documents_from_dir(directory: Path) -> List[Document]:
    all_docs: List[Document] = []

    for file_path in directory.iterdir():
        if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            all_docs.extend(load_document(file_path))

    return all_docs
