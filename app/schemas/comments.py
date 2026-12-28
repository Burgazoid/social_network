from datetime import datetime
from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


class CommentOut(BaseModel):
    id: int
    text: str
    author_id: int
    post_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}