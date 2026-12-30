from src.ingestion.parser import list_files, load_file
from src.ingestion.chunker import split_documents
from src.ingestion.indexer import file_hash, indexed_files, remove, add

files = {str(p): p for p in list_files()}
old = indexed_files()

for source in old:
    if source not in files:
        remove(source)
        print("Removed:", source)

for source, path in files.items():
    h = file_hash(path)
    if old.get(source) == h:
        continue
    docs = load_file(path)
    for d in docs:
        d.metadata["hash"] = h
    chunks = split_documents(docs)
    remove(source)
    add(chunks)
    print(f"Indexed: {source} ({len(chunks)} chunks)")

print("Done.")