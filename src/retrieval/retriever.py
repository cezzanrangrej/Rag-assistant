import re
from langchain_chroma import Chroma
from langchain_core.documents import Document
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from src.embedder import get_embedder
from config import DB_DIR, COLLECTION, RERANK_MODEL, CANDIDATES, TOP_N, MODE

db = Chroma(collection_name=COLLECTION, persist_directory=DB_DIR,
            embedding_function=get_embedder())
reranker = CrossEncoder(RERANK_MODEL, device="cpu")

def tokens(text):
    return re.findall(r"\w+", text.lower())

data = db.get(include=["documents", "metadatas"])
ALL = [Document(page_content=t, metadata=m)
       for t, m in zip(data["documents"], data["metadatas"])]
bm25 = BM25Okapi([tokens(d.page_content) for d in ALL])

def candidates(query, module=None):
    flt = {"module": module} if module is not None else None
    dense = db.similarity_search(query, k=CANDIDATES, filter=flt)
    scores = bm25.get_scores(tokens(query))
    order = sorted(range(len(ALL)), key=lambda i: scores[i], reverse=True)
    sparse = [ALL[i] for i in order if scores[i] > 0 and
              (module is None or ALL[i].metadata.get("module") == module)][:CANDIDATES]
    if MODE == "vector":
        sparse = []
    unique = {(d.metadata["source"], d.metadata.get("page"),
               d.metadata["start_index"]): d for d in dense + sparse}
    return list(unique.values())

def page_text(source, page):
    got = db.get(where={"$and": [{"source": source}, {"page": page}]})
    parts = sorted(zip(got["metadatas"], got["documents"]),
                   key=lambda x: x[0]["start_index"])
    text, end = "", 0
    for meta, content in parts:
        body = content.split("\n", 1)[1]   # drop the file-name line
        start = meta["start_index"]
        text += ("\n" if start > end else "") + body[max(0, end - start):]
        end = max(end, start + len(body))
    return text

def best_pages(query, docs, n):
    if not docs:
        return []
    if MODE == "full":
        scores = reranker.predict([(query, d.page_content) for d in docs])
    else:
        scores = [-i for i in range(len(docs))]  # keep search order
    out, seen = [], set()
    for i in sorted(range(len(docs)), key=lambda i: scores[i], reverse=True):
        d = docs[i]
        source, page = d.metadata["source"], d.metadata.get("page")
        key = (source, page if page is not None else d.metadata["start_index"])
        if key in seen:
            continue
        seen.add(key)
        if page is not None:  # PDF: send the whole page to the LLM
            d = Document(page_content=page_text(source, page), metadata=d.metadata)
        out.append(d)
        if len(out) == n:
            break
    return out

def retrieve(question):
    found = re.findall(r"modules?[\s-]*(\d+(?:\s*(?:,|&|and|n)\s*\d+)*)", question.lower())
    modules = [int(n) for group in found for n in re.findall(r"\d+", group)]
    if not modules:
        return best_pages(question, candidates(question), TOP_N)
    docs = []
    for m in modules:
        docs += best_pages(question, candidates(question, m),
                           max(2, TOP_N // len(modules)))
    return docs