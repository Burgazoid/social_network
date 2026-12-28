from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, or_, and_, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models import User, Message
from app.schemas.messages import MessageCreate, MessageOut

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
async def send_message(
    data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    recipient = await db.scalar(select(User).where(User.nickname == data.recipient_nickname))
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient not found")
    if recipient.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot message yourself")

    msg = Message(
        sender_id=current_user.id,
        recipient_id=recipient.id,
        text=data.text,
    )
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return msg


@router.get("/{nickname}", response_model=list[MessageOut])
async def get_dialog(
    nickname: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
):
    other = await db.scalar(select(User).where(User.nickname == nickname))
    if not other:
        raise HTTPException(status_code=404, detail="User not found")

    result = await db.execute(
        select(Message)
        .where(
            or_(
                and_(Message.sender_id == current_user.id, Message.recipient_id == other.id),
                and_(Message.sender_id == other.id, Message.recipient_id == current_user.id),
            )
        )
        .order_by(Message.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()