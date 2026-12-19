from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__="users"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]=mapped_column(String(30))
    last_name: Mapped[str]=mapped_column(String(30))
    nickname: Mapped[str]=mapped_column(String(30), unique=True)
    email_address: Mapped[str]=mapped_column(String(254), unique=True)
    posts: Mapped[list["Post"]] = relationship(back_populates="author")
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)