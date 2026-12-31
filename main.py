from src.retrieval.retriever import retrieve
from src.retrieval.prompts import build_prompt
from src.retrieval.llm import get_llm

llm = get_llm()
history = []  # recent (question, answer) pairs

def standalone(question):
    """Rewrite a follow-up so it makes sense on its own."""
    if not history:
        return question
    chat = "\n".join(f"User: {q}\nAssistant: {a[:300]}" for q, a in history)
    prompt = f"""Conversation so far:
{chat}

New question: {question}

If the new question depends on the conversation (words like "it", "that", "more"),
rewrite it so it makes sense on its own. Otherwise repeat it unchanged.
Reply with the question only."""
    return llm.invoke(prompt).content.strip() or question

while question := input("\nAsk (Enter to quit, 'new' to reset): "):
    if question.lower() == "new":
        history.clear()
        continue

    query = standalone(question)
    if query != question:
        print("Understood as:", query)

    docs = retrieve(query)

    print("\nRetrieved:")
    for d in docs:
        print(" -", d.metadata["source"], "page", d.metadata.get("page", 0) + 1)

    print("\nAnswer: ", end="")
    answer = ""
    for part in llm.stream(build_prompt(query, docs)):
        print(part.content, end="", flush=True)
        answer += part.content
    print()

    history.append((question, answer))
    history[:] = history[-3:]  # keep the last 3 turns