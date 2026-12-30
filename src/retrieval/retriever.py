import re
from langchain_chroma import Chroma
from src.embedder import get_embedder
from config import DB_DIR, COLLECTION, TOP_K

db = Chroma(collection_name=COLLECTION, persist_directory=DB_DIR,
            embedding_function=get_embedder())

def retrieve(question):
    found = re.findall(r"modules?[\s-]*(\d+(?:\s*(?:,|&|and|n)\s*\d+)*)", question.lower())
    modules = [int(n) for group in found for n in re.findall(r"\d+", group)]
    if not modules:
        return db.similarity_search(question, k=TOP_K)
    docs = []
    for m in modules:
        docs += db.similarity_search(question, k=max(2, TOP_K // len(modules)),
                                     filter={"module": m})
    return docs