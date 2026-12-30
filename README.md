# Local RAG Assistant
 
A personal assistant that answers questions from your own documents. It runs on your machine using LangChain, Chroma and Ollama.
 
## How it works
 
```
Indexing:   files -> parser -> chunker -> embedding model -> Chroma
Answering:  question -> embedding model -> retriever -> prompt -> LLM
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
 