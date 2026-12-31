from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP

def split_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP, add_start_index=True)
    chunks = [c for c in splitter.split_documents(docs)
              if len(c.page_content.strip()) > 20]
    for c in chunks:
        c.page_content = f"{Path(c.metadata['source']).stem}\n{c.page_content}"
    return chunks