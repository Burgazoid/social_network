from pydantic import BaseModel, Field

class UserPublic(BaseModel):
    id: int
    nickname: str
    first_name: str
    last_name: str

    model_config = {"from_attributes": True}

class UserUpdate(BaseModel):
    first_name: str | None = Field(default=None, max_length=30)
    last_name: str | None = Field(default=None, max_length=30)
