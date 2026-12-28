from pydantic import BaseModel


class LikeOut(BaseModel):
    user_id: int
    post_id: int

    model_config = {"from_attributes": True}