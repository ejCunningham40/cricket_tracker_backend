from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, model_validator
from sqlalchemy.orm import Session

from .auth import get_current_user
from ..database import SessionLocal
from ..models import User, TrainingSession, UserRole

router = APIRouter(
    prefix='/training_sessions',
    tags=['training_sessions'],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[User, Depends(get_current_user)]


class CreateTrainingSessionRequest(BaseModel):
    notes: Optional[str] = Field(None, description="Optional notes for the training session")

    # Bowling
    bowling_length: Optional[int] = Field(None, ge=0, description="Length of bowling session in min")
    technical_balls_bowled: Optional[int] = Field(None, ge=0)
    target_balls_bowled: Optional[int] = Field(None, ge=0)
    practice_balls_bowled: Optional[int] = Field(None, ge=0)
    bowling_intensity: Optional[int] = Field(None, ge=0, le=10, description="Intensity from 0 to 10")

    # Batting
    batting_length: Optional[int] = Field(None, ge=0, description="Length of batting session in min")
    batting_intensity: Optional[int] = Field(None, ge=0, le=10)

    # Fielding
    fielding_length: Optional[int] = Field(None, ge=0, description="Length of batting session in min")
    fielding_intensity: Optional[int] = Field(None, ge=0, le=10)

    @model_validator(mode="after")
    def at_least_one_field_present(self):
        # Exclude None fields and check if anything remains
        non_null_fields = {k: v for k, v in self.model_dump().items() if v is not None}
        if not non_null_fields:
            raise ValueError("At least one field must be provided to create a training session.")
        return self


""" --------------------------------------
Endpoints
-------------------------------------- """


@router.get("/", status_code=status.HTTP_200_OK)
async def read_all(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail='Authentication failed')
    user = db.merge(user)
    return user.training_sessions


@router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_training_session(user: user_dependency, db: db_dependency, payload: CreateTrainingSessionRequest):
    if user is None:
        raise HTTPException(status_code=401, detail='Authentication failed.')

    training_session_model = TrainingSession(**payload.model_dump(), user_id=user.id)  # type: ignore

    db.add(training_session_model)
    db.commit()
    db.refresh(training_session_model)

    return training_session_model


@router.patch("/{session_id}", status_code=status.HTTP_200_OK)
async def update_training_session(
        session_id: int,
        user: user_dependency,
        db: db_dependency,
        payload: CreateTrainingSessionRequest
):
    if user is None:
        raise HTTPException(status_code=401, detail='Authentication failed.')

    ts = db.query(TrainingSession).filter(TrainingSession.id == session_id).first()
    if ts is None:
        raise HTTPException(status_code=404, detail='Not found.')

    if user.id != ts.user_id and user.role != UserRole.admin:
        raise HTTPException(status_code=401, detail='Authentication failed.')

    update_data = payload.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(ts, k, v)
    db.commit()
    db.refresh(ts)
    return ts
