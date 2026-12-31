DATA_DIR = "data"
DB_DIR = "chroma_db"
COLLECTION = "my_data"

PROVIDER = "openai"   # or "ollama" to stay fully local
OPENAI_MODEL = "gpt-6-luna"

EMBED_MODEL = "BAAI/bge-small-en-v1.5"
LLM_MODEL = "qwen2.5:3b"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 4
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"  # small, English only
CANDIDATES = 20
TOP_N = 3
MODE = "full"  # "vector", "hybrid" or "full"