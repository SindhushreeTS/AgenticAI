from dotenv import load_dotenv
import os

load_dotenv()


class Settings:

    SERP_API_KEY = os.getenv("SERPAPI_API_KEY")

    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")

    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")


settings = Settings()