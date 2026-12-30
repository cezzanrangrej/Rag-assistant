import hashlib
from langchain_chroma import Chroma
from src.embedder import get_embedder
from config import DB_DIR, COLLECTION

db = Chroma(collection_name=COLLECTION, persist_directory=DB_DIR,
            embedding_function=get_embedder())

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def indexed_files():
    metas = db.get(include=["metadatas"])["metadatas"]
    return {m["source"]: m.get("hash") for m in metas}

def remove(source):
    ids = db.get(where={"source": source})["ids"]
    if ids:
        db.delete(ids=ids)

def add(chunks):
    for i in range(0, len(chunks), 1000):
        db.add_documents(chunks[i:i + 1000])