from src.ingestion.parser import load_documents
from src.ingestion.chunker import split_documents
from src.ingestion.indexer import store

docs = load_documents()
chunks = split_documents(docs)

if not chunks:
    raise SystemExit("No text found. Check the files in data/.")

store(chunks)
print(f"Indexed {len(docs)} pages/files as {len(chunks)} chunks.")