from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.posts import router as posts_router

app = FastAPI(title="Social Network")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(posts_router)


@app.get("/health")
async def health():
    return {"status": "ok"}