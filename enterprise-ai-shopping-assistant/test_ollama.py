from crewai import LLM

llm = LLM(
    model="ollama/qwen3:8b",
    base_url="http://localhost:11434",
    temperature=0
)

response = llm.call(
    "Say hello in one sentence."
)

print(response)