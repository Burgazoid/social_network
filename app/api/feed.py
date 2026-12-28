from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models import Post, Follow, User
from app.schemas.posts import PostOut

router = APIRouter(prefix="/feed", tags=["feed"])


@router.get("", response_model=list[PostOut])
async def get_feed(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
):
    result = await db.execute(
        select(Post)
        .join(Follow, Follow.following_id == Post.author_id)
        .where(Follow.follower_id == current_user.id)
        .order_by(Post.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()