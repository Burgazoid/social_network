from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, or_, and_, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models import User, Message
from app.schemas.messages import MessageCreate, MessageOut, DialogOut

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


@router.get("", response_model=list[DialogOut])
async def list_dialogs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Message)
        .where(
            or_(
                Message.sender_id == current_user.id,
                Message.recipient_id == current_user.id,
            )
        )
        .order_by(Message.created_at.desc())
    )
    all_messages = result.scalars().all()

    dialogs: dict[int, Message] = {}
    for msg in all_messages:
        other_id = msg.recipient_id if msg.sender_id == current_user.id else msg.sender_id
        if other_id not in dialogs:
            dialogs[other_id] = msg

    if not dialogs:
        return []
    other_ids = list(dialogs.keys())
    users_result = await db.execute(select(User).where(User.id.in_(other_ids)))
    users_by_id = {u.id: u for u in users_result.scalars().all()}
    unread_result = await db.execute(
        select(Message.sender_id, func.count())
        .where(
            Message.recipient_id == current_user.id,
            Message.is_read == False,  # noqa: E712
            Message.sender_id.in_(other_ids),
        )
        .group_by(Message.sender_id)
    )
    unread_by_sender = {row[0]: row[1] for row in unread_result.all()}

    return [
        DialogOut(
            user_nickname=users_by_id[other_id].nickname,
            last_message=MessageOut.model_validate(msg),
            unread_count=unread_by_sender.get(other_id, 0),
        )
        for other_id, msg in dialogs.items()
    ]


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


@router.patch("/{message_id}/read", response_model=MessageOut)
async def mark_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    msg = await db.get(Message, message_id)
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    if msg.recipient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your message")
    msg.is_read = True
    await db.commit()
    await db.refresh(msg)
    return msg