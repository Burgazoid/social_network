from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models import User, Post, Like

router = APIRouter(prefix="/posts", tags=["likes"])


@router.post("/{post_id}/like", status_code=status.HTTP_201_CREATED)
async def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    existing = await db.get(Like, (current_user.id, post_id))
    if existing:
        raise HTTPException(status_code=409, detail="Already liked")

    like = Like(user_id=current_user.id, post_id=post_id)
    db.add(like)
    post.likes_count += 1
    await db.commit()
    return {"detail": "Liked", "likes_count": post.likes_count}


@router.delete("/{post_id}/like", status_code=status.HTTP_204_NO_CONTENT)
async def unlike_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    like = await db.get(Like, (current_user.id, post_id))
    if not like:
        raise HTTPException(status_code=404, detail="Not liked")

    await db.delete(like)
    post.likes_count = max(0, post.likes_count - 1)
    await db.commit()
    return None


@router.get("/{post_id}/likes")
async def get_likes(post_id: int, db: AsyncSession = Depends(get_db)):
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    result = await db.execute(
        select(User)
        .join(Like, Like.user_id == User.id)
        .where(Like.post_id == post_id)
    )
    users = result.scalars().all()
    return {
        "likes_count": post.likes_count,
        "users": [{"id": u.id, "nickname": u.nickname} for u in users],
    }