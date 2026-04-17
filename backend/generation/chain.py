from typing import List
from langchain_core.documents import Document

from generation.prompt import rag_prompt
from generation.llm import get_llm
from vectorstore.retriever import get_retriever


def format_docs(docs: List[Document]) -> str:
    formatted_chunks = []

    for doc in docs:
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "N/A")
        content = doc.page_content

        formatted_chunks.append(
            f"[source: {source}, page: {page}]\n{content}"
        )

    return "\n\n".join(formatted_chunks)


class RAGChain:
    def __init__(self, retriever=None, llm=None):
        self.retriever = retriever or get_retriever()
        self.llm = llm or get_llm()
        # Use LCEL (LangChain Expression Language) instead of deprecated LLMChain
        self.chain = rag_prompt | self.llm

    def run(self, query: str) -> dict:
        docs = self.retriever.invoke(query)
        context = format_docs(docs)

        answer = self.chain.invoke(
            {
                "context": context,
                "question": query,
            }
        )

        return {
            "query": query,
            "answer": answer,
            "sources": [
                {
                    "source": d.metadata.get("source"),
                    "page": d.metadata.get("page"),
                }
                for d in docs
            ],
        }
