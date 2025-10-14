from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from starlette import status

from .auth import get_current_user
from ..database import SessionLocal
from ..models import User, UserRole

router = APIRouter(
    prefix='/user',
    tags=['user']
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[User, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


class UserVerification(BaseModel):
    password: str
    new_password: str = Field(min_length=6)


class UpdateUserRequest(BaseModel):
    email: Optional[str] = Field(None)
    username: Optional[str] = Field(None)
    first_name: Optional[str] = Field(None)
    last_name: Optional[str] = Field(None)
    password: Optional[str] = Field(None)
    phone_number: Optional[str] = Field(None)


""" --------------------------------------
Endpoints
-------------------------------------- """


@router.get("/", status_code=status.HTTP_200_OK)
async def get_user(user: user_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail='Authentication failed')
    return user


@router.patch("/", status_code=status.HTTP_200_OK)
async def update_user(
    user: user_dependency,
    db: db_dependency,
    payload: UpdateUserRequest
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed.")

    # Ensure the user instance is attached to the current session
    db_user = db.get(User, user.id)  # or db.query(User).get(user.id)

    update_data = payload.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(db_user, k, v)

    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
        user: user_dependency,
        db: db_dependency
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed.")

    db_user = db.get(User, user.id)

    db.delete(db_user)
    db.commit()


@router.patch("/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_user_password(
        user: user_dependency,
        db: db_dependency,
        user_verification: UserVerification
):
    if user is None:
        raise HTTPException(status_code=401, detail='Authentication failed')

    if not bcrypt_context.verify(user_verification.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Error on password change.')

    user.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.commit()
