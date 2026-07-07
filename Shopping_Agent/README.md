# Shopping Assistant AI (LangGraph + Ollama + FastAPI + Streamlit)

Multi-agent shopping assistant that can:
- Search and compare products
- Recommend the best product based on budget, reviews, offers, and discounts
- Ask users to choose a product
- Add products to cart
- Answer product questions
- Track order status

## Tech Stack
- Python
- LangGraph (multi-agent orchestration)
- Ollama (local LLM)
- FastAPI (backend API)
- Streamlit (frontend chat UI)
- SQLite + CSV product catalog

## 1) Setup
```bash
cd shopping_ai_assistant
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Make sure Ollama is running locally:
```bash
ollama serve
ollama pull llama3.1:8b
```

## 2) Run FastAPI
```bash
uvicorn backend.main:app --reload --port 8000
```

## 3) Run Streamlit
Open a second terminal:
```bash
streamlit run frontend/app.py
```

## API Examples
- `POST /chat`
- `GET /products/search?query=headphone&budget=300`
- `POST /cart/add`
- `GET /orders/ORD-1001?user_id=u1`

## Sample chat prompts
- "I need the best headphones under 300"
- "Compare 1 and 2"
- "Add product 1 quantity 2"
- "Where is my order ORD-1001?"
