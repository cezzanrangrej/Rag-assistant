from src.ingestion.parser import list_files, load_file
from src.retrieval.retriever import retrieve

for p in list_files():
    if "MODULE" not in p.name:
        for i, d in enumerate(load_file(p), 1):
            print(f"\n=== {p.name} page {i}: {len(d.page_content)} characters")
            print(d.page_content[:600])

for q in ["What is my usn?", "Which subject did I score the highest in?"]:
    print("\nQ:", q)
    for d in retrieve(q):
        print("  ->", d.metadata["source"], "page", d.metadata.get("page", 0) + 1)