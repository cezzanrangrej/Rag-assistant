from datetime import date

def build_prompt(question, docs):
    context = "\n\n".join(
        f"[{d.metadata['source']}, page {d.metadata.get('page', 0) + 1}]\n{d.page_content}"
        for d in docs)
    return f"""Today: {date.today()}
Answer only from the context and cite the file and page.
If the answer isn't there, say you don't know.

Context:
{context}

Question: {question}"""