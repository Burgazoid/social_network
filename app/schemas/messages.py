from datetime import datetime
from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    recipient_nickname: str
    text: str = Field(min_length=1, max_length=5000)


class MessageOut(BaseModel):
    id: int
    sender_id: int
    recipient_id: int
    text: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class DialogOut(BaseModel):
    user_nickname: str
    last_message: MessageOut
    unread_count: int