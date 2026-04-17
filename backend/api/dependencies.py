from functools import lru_cache

from generation.llm import get_llm
from vectorstore.retriever import get_retriever
from generation.chain import RAGChain

# lru_cache ensures single initialization
@lru_cache
def get_rag_chain():
    llm = get_llm()
    retriever = get_retriever()
    return RAGChain(retriever=retriever, llm=llm)
