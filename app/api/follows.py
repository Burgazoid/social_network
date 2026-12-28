from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models import User, Follow
from app.schemas.follows import FollowStats

router = APIRouter(prefix="/users", tags=["follows"])


@router.post("/{nickname}/follow", status_code=status.HTTP_201_CREATED)
async def follow_user(
    nickname: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    target = await db.scalar(select(User).where(User.nickname == nickname))
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    if target.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")

    existing = await db.get(Follow, (current_user.id, target.id))
    if existing:
        raise HTTPException(status_code=409, detail="Already following")

    follow = Follow(follower_id=current_user.id, following_id=target.id)
    db.add(follow)
    await db.commit()
    return {"detail": "Followed", "follower_id": current_user.id, "following_id": target.id}


@router.delete("/{nickname}/follow", status_code=status.HTTP_204_NO_CONTENT)
async def unfollow_user(
    nickname: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    target = await db.scalar(select(User).where(User.nickname == nickname))
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    follow = await db.get(Follow, (current_user.id, target.id))
    if not follow:
        raise HTTPException(status_code=404, detail="Not following")

    await db.delete(follow)
    await db.commit()
    return None


@router.get("/{nickname}/followers", response_model=list[dict])
async def get_followers(nickname: str, db: AsyncSession = Depends(get_db)):
    target = await db.scalar(select(User).where(User.nickname == nickname))
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    result = await db.execute(
        select(User)
        .join(Follow, Follow.follower_id == User.id)
        .where(Follow.following_id == target.id)
    )
    users = result.scalars().all()
    return [{"id": u.id, "nickname": u.nickname} for u in users]


@router.get("/{nickname}/following", response_model=list[dict])
async def get_following(nickname: str, db: AsyncSession = Depends(get_db)):
    target = await db.scalar(select(User).where(User.nickname == nickname))
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    result = await db.execute(
        select(User)
        .join(Follow, Follow.following_id == User.id)
        .where(Follow.follower_id == target.id)
    )
    users = result.scalars().all()
    return [{"id": u.id, "nickname": u.nickname} for u in users]


@router.get("/{nickname}/stats", response_model=FollowStats)
async def get_stats(nickname: str, db: AsyncSession = Depends(get_db)):
    target = await db.scalar(select(User).where(User.nickname == nickname))
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    followers_count = await db.scalar(
        select(func.count()).select_from(Follow).where(Follow.following_id == target.id)
    )
    following_count = await db.scalar(
        select(func.count()).select_from(Follow).where(Follow.follower_id == target.id)
    )
    return FollowStats(
        followers_count=followers_count or 0,
        following_count=following_count or 0,
    )