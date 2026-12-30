from langchain_ollama import ChatOllama
from config import LLM_MODEL

def get_llm():
        return ChatOllama(model=LLM_MODEL, temperature=0, num_ctx=4096,
                      reasoning=False, num_predict=600, repeat_penalty=1.1)