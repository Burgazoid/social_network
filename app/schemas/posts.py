from datetime import datetime
from pydantic import BaseModel, Field

class PostCreate(BaseModel):
    text: str = Field(min_length=1, max_length=2200)

class PostUpdate(BaseModel):
    text: str = Field(min_length=1, max_length=2200)

class PostOut(BaseModel):
    id: int
    text: str
    author_id: int
    likes_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}