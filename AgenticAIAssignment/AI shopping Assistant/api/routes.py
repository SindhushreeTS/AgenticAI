from fastapi import APIRouter
from pydantic import BaseModel

from graph.graph_builder import graph

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
def chat(request: ChatRequest):

    result = graph.invoke(
        {
            "user_query": request.message
        }
    )

    return {
        "response": result["response"]
    }