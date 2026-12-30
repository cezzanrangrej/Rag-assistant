# Local RAG Assistant
 
A personal assistant that answers questions from your own documents. It runs on your machine using LangChain, Chroma and Ollama.
 
## How it works
 
```
Indexing:   files -> parser -> chunker -> embedding model -> Chroma
Answering:  question -> embedding model -> retriever -> prompt -> LLM
```
 
## Architecture
 
```mermaid
flowchart TD
    subgraph CFG["Configuration (config.py)"]
        C_PATHS["DATA_DIR=data | DB_DIR=chroma_db | COLLECTION=my_data"]
        C_MODELS["EMBED_MODEL=paraphrase-multilingual-MiniLM-L12-v2 | LLM_MODEL=qwen2.5:3b"]
        C_PARAMS["CHUNK_SIZE=800 | CHUNK_OVERLAP=100 | TOP_K=4"]
    end

    subgraph ING["Ingestion Pipeline (ingest.py)"]
        DATA[("data/ (.pdf, .txt, .md)")]
        LIST["list_files() (src/ingestion/parser.py)"]
        OLD["indexed_files() (src/ingestion/indexer.py)"]
        DEL{"Source deleted?"}
        REM_OLD["remove(source) (src/ingestion/indexer.py)"]
        HASH["file_hash() SHA-256 (src/ingestion/indexer.py)"]
        CHG{"Hash changed?"}
        SKIP["Skip unchanged file"]
        LOAD["load_file(): PyPDFLoader / TextLoader + module tag (src/ingestion/parser.py)"]
        META["Attach SHA-256 hash metadata (ingest.py)"]
        CHUNK["split_documents(): RecursiveCharacterTextSplitter (src/ingestion/chunker.py)"]
        REM_REP["remove(source) old chunks (src/ingestion/indexer.py)"]
        ADD["add(chunks) in batches of 1000 (src/ingestion/indexer.py)"]

        DATA --> LIST
        LIST --> DEL
        OLD --> DEL
        DEL -- "Yes" --> REM_OLD
        LIST --> HASH
        HASH --> CHG
        OLD --> CHG
        CHG -- "No" --> SKIP
        CHG -- "Yes" --> LOAD
        LOAD --> META
        META --> CHUNK
        CHUNK --> REM_REP
        REM_REP --> ADD
    end

    subgraph STORE["Embedding and Vector Store"]
        EMB["get_embedder(): HuggingFaceEmbeddings, CPU, normalized (src/embedder.py)"]
        DB[("Chroma Vector DB: chroma_db/ (collection: my_data)")]
        EMB --> DB
    end

    subgraph QRY["Retrieval and Generation Pipeline (main.py)"]
        Q["User Question (CLI input)"]
        MOD{"Module mentioned? (regex in src/retrieval/retriever.py)"}
        FSIM["Filtered similarity_search by module, k=max(2, TOP_K // n)"]
        SIM["similarity_search, k=TOP_K"]
        DOCS["Retrieved Chunks (source, page)"]
        PROMPT["build_prompt(): date, rules, context, question (src/retrieval/prompts.py)"]
        LLM["get_llm(): ChatOllama qwen2.5:3b (temp=0, num_ctx=4096, num_predict=600, repeat_penalty=1.1, reasoning=False) (src/retrieval/llm.py)"]
        OUT["Print Citations + Stream Answer (main.py)"]

        Q --> MOD
        MOD -- "Yes" --> FSIM
        MOD -- "No" --> SIM
        DOCS --> PROMPT
        Q --> PROMPT
        PROMPT --> LLM
        LLM --> OUT
        DOCS --> OUT
    end

    subgraph EVAL["Evaluation (evaluate.py)"]
        TESTS["TESTS: question, file name, expected page"]
        CHK["Match file substring and page + 1"]
        SCORE["Print PASS/FAIL and hit count"]

        TESTS --> CHK
        CHK --> SCORE
    end

    REM_OLD --> DB
    REM_REP --> DB
    ADD --> EMB
    DB --> OLD

    FSIM -- "embed query" --> EMB
    FSIM -. "module filter" .-> DB
    SIM -- "embed query" --> EMB
    DB -- "top-k chunks" --> DOCS

    TESTS --> MOD
    DOCS --> CHK

    CFG -.-> ING
    CFG -.-> STORE
    CFG -.-> QRY
```
 
## Models
 
| Job | Model | Runs in |
|---|---|---|
| Embedding | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Python (CPU) |
| Answering | `qwen2.5:3b` | Ollama |
 
To change a model, edit `config.py`. After changing the embedding model, run `ingest.py` again.
 
## Requirements
 
- Python 3.12
- [Ollama](https://ollama.com)
- 8 GB RAM (an NVIDIA GPU with 4 GB of memory helps)
 
## Setup (Windows)
 
```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5:3b
```
 
The first run also downloads the embedding model, so it needs an internet connection.
 
## Usage
 
1. Put `.pdf`, `.txt` or `.md` files in `data/`.
2. Index them:
 
   ```powershell
   python ingest.py
   ```
 
3. Ask questions:
 
   ```powershell
   python main.py
   ```
 
Run `ingest.py` again whenever files are added, changed or removed. It rebuilds the whole index.
 
To search within one module, name it in the question, for example `What is the next-bit test in module 2?`. This works for files with `module` and a number in the file name.
 
## Limitations
 
- Scanned PDFs and images are not read (no OCR yet).
- Only a few chunks are retrieved, so "summarise the whole module" questions give partial answers.
- No chat memory: each question is answered on its own.
- Answers can be wrong. Check the cited page.
 
## Privacy
 
Your files and the index stay on your machine. `data/` and `chroma_db/` hold your content, so never commit them. Your `.gitignore` should contain:
 
```
.venv/
data/
chroma_db/
__pycache__/
```
 
## Roadmap
 
- [ ] OCR for scanned files
- [ ] Incremental indexing
- [ ] Keyword search alongside vector search
- [ ] Reranker
- [ ] Module summaries
 