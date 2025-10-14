# from typing import Annotated
#
# from fastapi import APIRouter, Depends, HTTPException, Path, status
# from pydantic import BaseModel, Field
# from sqlalchemy.orm import Session
# from starlette.responses import RedirectResponse
#
# from .auth import get_current_user
# from ..database import SessionLocal
# from ..models import Items
#
# from .utils import db_dependency, user_dependency, get_db
#
# router = APIRouter(
#     prefix='/items',
#     tags=['items'],
# )
#
#
# # def get_db():
# #     db = SessionLocal()
# #     try:
# #         yield db
# #     finally:
# #         db.close()
#
#
# # db_dependency = Annotated[Session, Depends(get_db)]
# # user_dependency = Annotated[dict, Depends(get_current_user)]
#
#
# class ItemRequest(BaseModel):
#     title: str = Field(min_length=3)
#     description: str = Field(min_length=3, max_length=100)
#     value: int = Field(gt=0, lt=6)
#     active: bool
#
#
# """ --------------------------------------
# Endpoints
# -------------------------------------- """
#
#
# @router.get("/", status_code=status.HTTP_200_OK)
# async def read_all(user: user_dependency, db: db_dependency):
#     if user is None:
#         raise HTTPException(status_code=401, detail='Authentication failed')
#     return db.query(Items).filter(Items.owner_id == user.get('id')).all()
#
#
# @router.get("/item/{item_id}", status_code=status.HTTP_200_OK)
# async def read_item(user: user_dependency, db: db_dependency, item_id: int = Path(gt=0)):
#     if user is None:
#         raise HTTPException(status_code=401, detail='Authentication failed')
#     item_model = db.query(Items).filter(Items.id == item_id).filter(Items.owner_id == user.get('id')).first()
#     if item_model is not None:
#         return item_model
#     raise HTTPException(status_code=404, detail='Item not found.')
#
#
# @router.post("/item", status_code=status.HTTP_201_CREATED)
# async def create_item(user: user_dependency, db: db_dependency, item_request: ItemRequest):
#
#     if user is None:
#         raise HTTPException(status_code=401, detail='Authentication failed')
#     item_model = Items(**item_request.model_dump(), owner_id=user.get('id'))
#
#     db.add(item_model)
#     db.commit()
#
#
# @router.put("/item/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def update_item(user: user_dependency,
#                       db: db_dependency,
#                       item_request: ItemRequest,
#                       item_id: int = Path(gt=0)):
#
#     if user is None:
#         raise HTTPException(status_code=401, detail='Authentication failed')
#
#     item_model = db.query(Items).filter(Items.id == item_id).filter(Items.owner_id == user.get('id')).first()
#     if item_model is None:
#         raise HTTPException(status_code=404, detail='Item not found.')
#
#     item_model.title = item_request.title
#     item_model.description = item_request.description
#     item_model.value = item_request.value
#     item_model.active = item_request.active
#
#     db.add(item_model)
#     db.commit()
#
#
# @router.delete("/item/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_item(user: user_dependency, db: db_dependency, item_id: int = Path(gt=0)):
#
#     if user is None:
#         raise HTTPException(status_code=401, detail='Authentication failed')
#
#     item_model = db.query(Items).filter(Items.id == item_id).filter(Items.owner_id == user.get('id')).first()
#
#     if item_model is None:
#         raise HTTPException(status_code=404, detail='Item not found.')
#
#     db.query(Items).filter(Items.id == item_id).filter(Items.owner_id == user.get('id')).delete()
#     db.commit()
