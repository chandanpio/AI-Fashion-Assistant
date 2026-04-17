import requests
import streamlit as st

API_URL = "http://localhost:8000/query"

st.set_page_config(page_title="RAG Document QA", layout="centered")
st.title("📄 Intelligent Document QA")

question = st.text_input(
    "Ask a question about your documents",
    placeholder="What is the leave policy?",
)

top_k = st.slider("Number of sources", 1, 10, 5)

if st.button("Ask"):
    if not question.strip():
        st.warning("Please enter a question")
    else:
        with st.spinner("Thinking..."):
            response = requests.post(
                API_URL,
                json={"question": question, "top_k": top_k},
                timeout=60,
            )

        if response.status_code == 200:
            data = response.json()

            st.subheader("Answer")
            st.write(data["answer"])

            st.subheader("Sources")
            for src in data["sources"]:
                st.write(f"- {src['source']} (page {src['page']})")
        else:
            st.error("Failed to get response from backend")
