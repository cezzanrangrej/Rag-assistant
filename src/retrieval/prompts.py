from datetime import date
from pathlib import Path

def build_prompt(question, docs):
    path = Path("about_me.md")
    profile = path.read_text(encoding="utf-8") if path.exists() else ""
    context = "\n\n".join(
        f"[{d.metadata['source']}, page {d.metadata.get('page', 0) + 1}]\n{d.page_content}"
        for d in docs)
    return f"""You are the user's personal assistant. The context below comes from the user's own files.
"I" and "my" in the question mean the user. Today is {date.today()}.

User profile:
{profile}

Context:
{context}

Question: {question}

Read all of the context before answering. Wording may differ from the question (for example, "SDE Intern" is an internship). Answer directly from the profile and context, and name the file. Only if nothing in them is relevant, say "I don't know from your files." Do not use outside knowledge.Keep resume sections separate: work done at a job or internship includes only what is listed under that role, not under Projects."""