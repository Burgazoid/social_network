from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.posts import router as posts_router
from app.api.follows import router as follows_router
from app.api.feed import router as feed_router
from app.api.likes import router as likes_router
from app.api.comments import router as comments_router
from app.api.messages import router as messages_router

import uvicorn

app = FastAPI(title="Social Network")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(posts_router)
app.include_router(follows_router)
app.include_router(feed_router)
app.include_router(likes_router)
app.include_router(comments_router)
app.include_router(messages_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

