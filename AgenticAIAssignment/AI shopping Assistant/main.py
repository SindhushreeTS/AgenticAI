from fastapi import FastAPI

from api.routes import router

app = FastAPI(
    title="AI Shopping Assistant"
)

app.include_router(router)