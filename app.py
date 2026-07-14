import streamlit as st
from query import ask

st.set_page_config(
    page_title="WWII Soldier History RAG",
    page_icon="🎖️",
    layout="wide",
)

import streamlit as st
from query import ask

st.title("WWII Soldier History RAG")
st.write("Ask a question about American soldiers' experiences in the European theater.")

question = st.text_input("Your question:")

if question:
    with st.spinner("Searching sources..."):
        answer, retrieved = ask(question)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("Answer")
        st.write(answer)
    with col2:
        st.subheader("Sources")
        for chunk, meta in retrieved:
            with st.expander(f"{meta['source']} (chunk {meta['chunk_index']})"):
                st.write(chunk)
st.markdown("""
<style>
.stApp {
    background-color: #f5f0e8;
}
h1, h2, h3, h4, p, label, .stMarkdown, .stText {
    color: #3a3a2c !important;
}
.stTextInput input {
    background-color: #ffffff !important;
    color: #3a3a2c !important;
    border: 1px solid #8a7c5c;
}
</style>
""", unsafe_allow_html=True)
