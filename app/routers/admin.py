# from typing import Annotated
#
# from fastapi import APIRouter, Depends, HTTPException, Path
# from sqlalchemy.orm import Session
# from starlette import status
#
# from .auth import get_current_user
# from ..database import SessionLocal
# from ..models import Items, User
#
# router = APIRouter(
#     prefix='/admin',
#     tags=['admin']
# )
#
#
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()
#
#
# db_dependency = Annotated[Session, Depends(get_db)]
# user_dependency = Annotated[User, Depends(get_current_user)]
#
#
# @router.get("/item", status_code=status.HTTP_200_OK)
# async def read_all(user: user_dependency, db: db_dependency):
#     if user is None or user.get('user_role') != 'admin':
#         raise HTTPException(status_code=401, detail="Authentication failed.")
#     return db.query(Items).all()
#
#
# @router.delete("/item/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_item(user: user_dependency, db: db_dependency, item_id: int = Path(gt=0)):
#     if user is None or user.get('user_role') != 'admin':
#         raise HTTPException(status_code=401, detail="Authentication failed.")
#
#     item_model = db.query(Items).filter(Items.id == item_id).first()
#     if item_model is None:
#         raise HTTPException(status_code=404, detail="Item not found.")
#
#     db.query(Items).filter(Items.id == item_id).delete()
#     db.commit()
