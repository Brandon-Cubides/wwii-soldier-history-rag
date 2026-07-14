"""
Step 1 of the RAG pipeline: turn a folder of .txt source documents
into a searchable local vector database.

Setup:
    pip install chromadb

Usage:
    Put your cleaned .txt files in a folder called "sources/"
    Run: python3 ingest.py
"""

import os
import glob
import chromadb
from dotenv import load_dotenv
load_dotenv()
SOURCES_DIR = "sources"
CHUNK_SIZE = 800      # characters per chunk (roughly 150-200 words)
CHUNK_OVERLAP = 150   # overlap so we don't cut a sentence's meaning in half


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def main():
    # Persistent local database -- this creates a "chroma_db" folder
    # so your data survives between runs.
    client = chromadb.PersistentClient(path="chroma_db")

    # Chroma's default embedding model runs locally, free, no API key needed.
    collection = client.get_or_create_collection(name="history_sources")

    txt_files = glob.glob(os.path.join(SOURCES_DIR, "*.txt"))
    if not txt_files:
        print(f"No .txt files found in {SOURCES_DIR}/ -- add some source documents first.")
        return

    all_chunks = []
    all_ids = []
    all_metadata = []

    for filepath in txt_files:
        filename = os.path.basename(filepath)
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_ids.append(f"{filename}-{i}")
            all_metadata.append({"source": filename, "chunk_index": i})

        print(f"{filename}: {len(chunks)} chunks")

    # Store everything -- Chroma embeds the text automatically here.
    collection.upsert(
        documents=all_chunks,
        ids=all_ids,
        metadatas=all_metadata,
    )

    print(f"\nDone. {len(all_chunks)} total chunks stored in chroma_db/")


if __name__ == "__main__":
    main()
