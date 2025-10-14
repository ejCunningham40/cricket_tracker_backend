import enum
from datetime import date, datetime

from sqlalchemy import Boolean, Column, Date, DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .database import Base


# --------------------------
# Enums
# --------------------------
class UserRole(enum.Enum):
    player = "player"
    coach = "coach"
    admin = "admin"


class BowlingAction(enum.Enum):
    seam = "seam"
    off_spin = "off_spin"
    leg_spin = "leg_spin"


class BowlingArm(enum.Enum):
    left = "left"
    right = "right"


# --------------------------
# Mixins
# --------------------------
class BaseMixin:
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class UserMixin:
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)


# --------------------------
# User Model
# --------------------------
class User(BaseMixin, Base):
    __tablename__ = "users"

    email = Column(String, unique=True, nullable=False)
    username = Column(String, unique=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    role = Column(Enum(UserRole), default=UserRole.player, nullable=False)
    phone_number = Column(String)

    training_sessions = relationship("TrainingSession", back_populates="user", cascade="all, delete-orphan")
    matches = relationship("Match", back_populates="user", cascade="all, delete-orphan")
    workouts = relationship("Workout", back_populates="user", cascade="all, delete-orphan")
    recoveries = relationship("Recovery", back_populates="user", cascade="all, delete-orphan")
    tags = relationship("Tags", back_populates="user", cascade="all, delete-orphan")


# --------------------------
# Training Session
# --------------------------
class TrainingSession(BaseMixin, Base):
    __tablename__ = "training_sessions"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    notes = Column(String)

    # Bowling
    bowling_length = Column(Integer)
    technical_balls_bowled = Column(Integer)
    target_balls_bowled = Column(Integer)
    practice_balls_bowled = Column(Integer)
    bowling_intensity = Column(Integer)

    # Batting
    batting_length = Column(Integer)
    batting_intensity = Column(Integer)

    # Fielding
    fielding_length = Column(Integer)
    fielding_intensity = Column(Integer)

    user = relationship("User", back_populates="training_sessions")


# --------------------------
# Match related tables
# --------------------------
class Dismissal(BaseMixin, Base):
    __tablename__ = "dismissals"

    name = Column(String, nullable=False)
    bowling_action = Column(Enum(BowlingAction), default=BowlingAction.seam, nullable=False)
    bowling_arm = Column(Enum(BowlingArm), default=BowlingArm.right, nullable=False)

    matches = relationship("Match", back_populates="dismissal")


class MatchType(BaseMixin, Base):
    __tablename__ = "match_types"

    name = Column(String, nullable=False)
    number_of_overs = Column(Integer, nullable=False)

    matches = relationship("Match", back_populates="match_type", cascade="all, delete-orphan")


class Match(UserMixin, BaseMixin, Base):
    __tablename__ = "matches"

    overs_bowled = Column(Integer)
    overs_batted = Column(Integer)
    overs_fielded = Column(Integer, default=0)
    distance_covered = Column(Integer)

    dismissal_id = Column(Integer, ForeignKey("dismissals.id", ondelete="SET NULL"))
    match_type_id = Column(Integer, ForeignKey("match_types.id"), nullable=False)

    opposition = Column(String)

    user = relationship("User", back_populates="matches")
    dismissal = relationship("Dismissal", back_populates="matches", passive_deletes=True)
    match_type = relationship("MatchType", back_populates="matches")


# --------------------------
# Workout
# --------------------------
class WorkoutType(BaseMixin, Base):
    __tablename__ = "workout_types"

    name = Column(String, nullable=False)

    workouts = relationship("Workout", back_populates="workout_type", cascade="all, delete-orphan")


class Workout(UserMixin, BaseMixin, Base):
    __tablename__ = "workouts"

    date = Column(Date, default=date.today)
    length = Column(Integer, nullable=False)
    intensity = Column(Integer, nullable=False)
    average_hr = Column(Integer)
    max_hr = Column(Integer)
    notes = Column(String)

    workout_type_id = Column(Integer, ForeignKey("workout_types.id"), nullable=False)
    workout_subtype = Column(String)

    user = relationship("User", back_populates="workouts")
    workout_type = relationship("WorkoutType", back_populates="workouts")

    __mapper_args__ = {
        "polymorphic_identity": "workout",
        "polymorphic_on": workout_subtype
    }


# --------------------------
# Run
# --------------------------
class RunType(BaseMixin, Base):
    __tablename__ = "run_types"

    name = Column(String, nullable=False)

    runs = relationship("Run", back_populates="run_type", cascade="all, delete-orphan")


class Run(Workout):
    __tablename__ = "runs"
    id = Column(Integer, ForeignKey("workouts.id"), primary_key=True)

    distance = Column(Float, nullable=False)
    elevation_gain = Column(Integer)
    avg_pace = Column(Float)
    run_description = Column(String, default='Standard run.')

    run_type_id = Column(Integer, ForeignKey("run_types.id"), nullable=False)
    run_type = relationship("RunType", back_populates="runs")

    __mapper_args__ = {
        'polymorphic_identity': 'run',
    }


# --------------------------
# Recovery
# --------------------------
class RecoveryType(UserMixin, BaseMixin, Base):
    __tablename__ = "recovery_types"

    name = Column(String, nullable=False)

    recoveries = relationship("Recovery", back_populates="recovery_type", cascade="all, delete-orphan")


class Recovery(UserMixin, BaseMixin, Base):
    __tablename__ = "recoveries"

    length = Column(Integer, nullable=False)
    notes = Column(String)
    recovery_type_id = Column(Integer, ForeignKey("recovery_types.id"), nullable=False)

    user = relationship("User", back_populates="recoveries")
    recovery_type = relationship("RecoveryType", back_populates="recoveries")


# --------------------------
# Tags
# --------------------------
class TagType(UserMixin, BaseMixin, Base):
    __tablename__ = "tag_types"

    name = Column(String, nullable=False)

    tags = relationship("Tags", back_populates="tag_type", cascade="all, delete-orphan")


class Tags(UserMixin, BaseMixin, Base):
    __tablename__ = "tags"

    name = Column(String, nullable=False)

    tag_type_id = Column(Integer, ForeignKey("tag_types.id"), nullable=False)

    user = relationship("User", back_populates="tags")
    tag_type = relationship("TagType", back_populates="tags")
