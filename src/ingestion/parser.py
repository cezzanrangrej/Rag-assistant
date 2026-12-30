import re
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from config import DATA_DIR

def load_documents():
    docs = []
    for path in Path(DATA_DIR).rglob("*"):
        ext = path.suffix.lower()
        if ext == ".pdf":
            loader = PyPDFLoader(str(path))
        elif ext in (".txt", ".md"):
            loader = TextLoader(str(path), autodetect_encoding=True)
        else:
            continue
        loaded = loader.load()
        match = re.search(r"module[-_ ]*0*(\d+)", path.name, re.I)
        if match:
            for d in loaded:
                d.metadata["module"] = int(match.group(1))
        docs.extend(loaded)
    return docs