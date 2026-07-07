import os
from dotenv import load_dotenv

load_dotenv()

print(os.getenv("SERPER_API_KEY"))