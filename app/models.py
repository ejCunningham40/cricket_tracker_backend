from sqlalchemy import Boolean, Column, ForeignKey, Integer, String

from .database import Base


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    first_name = Column(Integer)
    last_name = Column(Integer)
    hashed_password = Column(Integer)
    is_active = Column(Boolean, default=True)
    role = Column(String)
    phone_number = Column(String)


class Items(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    value = Column(Integer)
    active = Column(Boolean)
    owner_id = Column(Integer, ForeignKey("users.id"))
