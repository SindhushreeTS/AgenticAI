from config import OPENAI_API_KEY, MODEL_NAME

print("API KEY:", OPENAI_API_KEY[:10] + "..." if OPENAI_API_KEY else "NOT FOUND")
print("MODEL:", MODEL_NAME)