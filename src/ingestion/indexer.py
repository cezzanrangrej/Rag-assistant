from langchain_chroma import Chroma
from src.embedder import get_embedder
from config import DB_DIR, COLLECTION

def store(chunks):
    db = Chroma(collection_name=COLLECTION, persist_directory=DB_DIR,
                embedding_function=get_embedder())
    db.reset_collection()  # full rebuild, avoids duplicates
    db.add_documents(chunks)