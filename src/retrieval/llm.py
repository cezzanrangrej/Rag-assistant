from config import PROVIDER, LLM_MODEL, OPENAI_MODEL

def get_llm():
    if PROVIDER == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=OPENAI_MODEL)
    from langchain_ollama import ChatOllama
    return ChatOllama(model=LLM_MODEL, temperature=0,
                      num_ctx=4096, num_predict=600)