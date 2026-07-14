"""
Step 2 of the RAG pipeline: ask a question, retrieve the most relevant
chunks from chroma_db, and have Claude answer using ONLY those chunks --
with citations back to the source file.

Run ingest.py first so chroma_db/ actually has content in it.

Usage:
    python3 query.py
"""

import chromadb
import anthropic
from dotenv import load_dotenv
load_dotenv()
TOP_K = 5  # how many chunks to retrieve per question

chroma_client = chromadb.PersistentClient(path="chroma_db")
collection = chroma_client.get_or_create_collection(name="history_sources")

claude_client = anthropic.Anthropic()

def retrieve(question, k=TOP_K):
    """Find the k most relevant chunks for a question."""
    results = collection.query(
        query_texts=[question],
        n_results=k,
    )
    chunks = results["documents"][0]
    metadatas = results["metadatas"][0]
    return list(zip(chunks, metadatas))


def build_context(retrieved):
    """Format retrieved chunks into a labeled block for the prompt."""
    parts = []
    for i, (chunk, meta) in enumerate(retrieved):
        label = f"[Source {i+1}: {meta['source']}, chunk {meta['chunk_index']}]"
        parts.append(f"{label}\n{chunk}")
    return "\n\n".join(parts)


def ask(question):
    retrieved = retrieve(question)
    context = build_context(retrieved)

    system_prompt = (
        "You are a research assistant answering questions using ONLY the "
        "provided historical source excerpts. Follow these rules strictly:\n"
        "1. Only use information found in the excerpts below.\n"
        "2. If the excerpts don't contain enough information to answer, say so clearly "
        "instead of guessing or using outside knowledge.\n"
        "3. After each claim, cite which source it came from, e.g. (Source 2).\n"
    )

    response = claude_client.messages.create(
        model="claude-sonnet-5",
        max_tokens=1000,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"Source excerpts:\n\n{context}\n\nQuestion: {question}",
            }
        ],
    )

    return response.content[0].text, retrieved


if __name__ == "__main__":
    print("Ask a question about your sources (type 'quit' to exit)\n")
    while True:
        question = input("Q: ").strip()
        if question.lower() in ("quit", "exit"):
            break
        if not question:
            continue

        answer, retrieved = ask(question)

        print(f"\nA: {answer}\n")
        print("--- Retrieved from ---")
        for chunk, meta in retrieved:
            print(f"  {meta['source']} (chunk {meta['chunk_index']})")
        print()
