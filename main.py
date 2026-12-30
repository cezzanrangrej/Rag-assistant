from src.retrieval.retriever import retrieve
from src.retrieval.prompts import build_prompt
from src.retrieval.llm import get_llm

llm = get_llm()

while question := input("\nAsk (Enter to quit): "):
    docs = retrieve(question)

    print("\nRetrieved:")
    for d in docs:
        print(" -", d.metadata["source"], "page", d.metadata.get("page", 0) + 1)

    print("\nAnswer: ", end="")
    for part in llm.stream(build_prompt(question, docs)):
        print(part.content, end="", flush=True)
    print()