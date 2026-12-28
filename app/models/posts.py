from sqlalchemy import String, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin


class Post(Base, TimestampMixin):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str]=mapped_column(String(2200))
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    likes_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    author: Mapped["User"] = relationship(back_populates="posts")
