# RAG Personal Assistant

A command-line assistant that answers questions from your own documents, built with LangChain, ChromaDB and OpenAI. It shows the files and pages it retrieved for each answer.

## Features

- Reads PDF, TXT, Markdown, PNG and JPG files, with OCR for scans and screenshots
- Incremental indexing: only new or changed files are processed
- Vector and BM25 keyword search, combined with Reciprocal Rank Fusion
- Cross-encoder reranking
- Filtering by module number, for example `module 2`
- Basic follow-up questions
- Personal profile (`about_me.md`) included in every prompt

## Architecture

```mermaid
flowchart TD
    subgraph ING["Indexing (ingest.py)"]
        DATA[("data/")] --> HASH{"New or changed?<br/>(SHA-256)"}
        HASH -- "No" --> SKIP["Skip"]
        HASH -- "Yes" --> PARSE["Parse text, OCR if needed"]
        PARSE --> CHUNK["Chunk and add metadata"]
        CHUNK --> EMB["Embed"]
        EMB --> DB[("ChromaDB")]
    end

    subgraph QRY["Answering (main.py)"]
        Q["Question"] --> VEC["Vector search"]
        Q --> BM["BM25 search"]
        VEC --> RRF["Rank fusion"]
        BM --> RRF
        RRF --> RR["Reranker: top 3"]
        RR --> PROMPT["Prompt: date, profile, context, question"]
        PROMPT --> LLM["OpenAI model"]
        LLM --> OUT["Answer and retrieved pages"]
    end

    DB --> VEC
    DB --> BM
```

## Models

| Job | Model | Runs |
|---|---|---|
| Embedding | `BAAI/bge-small-en-v1.5` | Locally (CPU) |
| Reranking | `cross-encoder/ms-marco-MiniLM-L-6-v2` | Locally (CPU) |
| OCR | RapidOCR | Locally |
| Answering | `gpt-6-luna` | OpenAI API |

The embedding and reranking models are aimed at English text.

## Setup (Windows, Command Prompt)

Requires Python 3.12 and an OpenAI API key.

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
setx OPENAI_API_KEY "your-key-here"
```

Open a new Command Prompt after `setx`. The first run downloads the local models.

In `config.py`, set:

```python
PROVIDER = "openai"
OPENAI_MODEL = "gpt-6-luna"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
MODE = "full"
```

## Usage

1. Put your files in `data/`.
2. Optionally, create `about_me.md` in the project folder with a few key facts.
3. Index the files:

   ```cmd
   python ingest.py
   ```

4. Ask questions:

   ```cmd
   python main.py
   ```

Type `new` to clear the conversation context, or press Enter on an empty line to quit.

Run `ingest.py` after adding, changing or removing files. After changing the embedding model or chunk settings, delete `chroma_db/` first.

## Evaluation

`python evaluate.py` checks whether the expected page is in the top 3 results. Measured on 26 self-written questions:

| Setup | Hit rate | MRR | Avg latency |
|---|---|---|---|
| Vector search (MiniLM embeddings) | 57.7% (15/26) | 0.462 | 51 ms |
| With reranker (MiniLM embeddings) | 80.8% (21/26) | 0.654 | 1134 ms |
| Current setup (bge-small, BM25, reranker) | 80.8% (21/26) | 0.647 | 976 ms |

Reranking gave the gain. Adding rank fusion with BM25, or switching the embedding model, did not change the hit rate. Latency is for retrieval only, and these numbers do not measure whether the answers are correct.

## Limitations

- OCR is unreliable on handwriting and blurry images, and can garble tables.
- Only the top 3 results are used, so whole-document summaries and comparisons across many files are incomplete.
- Follow-up handling is basic and not saved between sessions.
- Misspelled questions may miss the right page.
- Answers can be wrong. Check the source.

## Privacy

Files and the index are stored locally, but **the retrieved text, your question and `about_me.md` are sent to OpenAI** to generate each answer. Do not put passwords or ID numbers in your files.

Never commit personal data or keys. `.gitignore` should contain:

```
.venv/
data/
chroma_db/
about_me.md
__pycache__/
```

## Roadmap

- [ ] Streamlit chat interface
- [ ] Table-aware parsing for marksheets
- [ ] Larger test set, including unanswerable questions
- [ ] Module summaries