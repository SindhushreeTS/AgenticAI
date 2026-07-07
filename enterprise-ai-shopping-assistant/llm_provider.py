from crewai import LLM
from config import MODEL_NAME, OLLAMA_BASE_URL

llm = LLM(
    model=f"ollama/{MODEL_NAME}",
    base_url=OLLAMA_BASE_URL,
    temperature=0,
)