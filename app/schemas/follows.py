from pydantic import BaseModel


class FollowOut(BaseModel):
    follower_id: int
    following_id: int

    model_config = {"from_attributes": True}


class FollowStats(BaseModel):
    followers_count: int
    following_count: int