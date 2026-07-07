from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.schemas import ChatRequest, ChatResponse
from graph import shopping_graph

app = FastAPI(
    title="Enterprise AI Shopping Assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():

    return {
        "message": "Enterprise AI Shopping Assistant is running."
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    print("=" * 60)
    print("Incoming Request")
    print(request)

    result = shopping_graph.invoke(
        {
            "session_id": request.session_id,
            "query": request.message
        }
    )

    print(result)

    return ChatResponse(
        response=result["response"]
    )