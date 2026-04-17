from langchain_core.prompts import PromptTemplate

RAG_PROMPT_TEMPLATE = """
You are an AI assistant answering questions strictly based on the provided context.

Rules:
1. Use ONLY the information from the context below.
2. If the answer is not present in the context, say: "Insufficient information in the provided documents."
3. Format your answer in clean, readable markdown:
   - Use **bold** for emphasis
   - Use bullet points (-) or numbered lists (1., 2., 3.) for multiple items
   - Use proper paragraphs with line breaks for readability
   - Use `code` formatting for technical terms or commands
   - Use headings (##) to organize longer answers
4. Cite the source for factual statements naturally in the text (e.g., "According to [source], ...")
5. Do NOT use prior knowledge.
6. Keep your response clear, concise, and well-structured.

Context:
{context}

Question:
{question}

Answer:
"""

rag_prompt = PromptTemplate(
    template=RAG_PROMPT_TEMPLATE,
    input_variables=["context", "question"],
)
