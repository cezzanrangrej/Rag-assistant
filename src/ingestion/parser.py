import re
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from config import DATA_DIR

def list_files():
    return [p for p in Path(DATA_DIR).rglob("*")
            if p.suffix.lower() in (".pdf", ".txt", ".md")]

def load_file(path):
    if path.suffix.lower() == ".pdf":
        docs = PyPDFLoader(str(path)).load()
    else:
        docs = TextLoader(str(path), autodetect_encoding=True).load()
    match = re.search(r"module[-_ ]*0*(\d+)", path.name, re.I)
    if match:
        for d in docs:
            d.metadata["module"] = int(match.group(1))
    return docs