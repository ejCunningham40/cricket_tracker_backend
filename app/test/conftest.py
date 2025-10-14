# conftest.py
import warnings

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ..database import Base  # or wherever your SQLAlchemy engine is
from ..main import app
from ..models import TrainingSession, User
from ..routers.auth import bcrypt_context, get_current_user


# Ignore DeprecationWarning from passlib.utils
warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    module="passlib"
)


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def db_session():
    db = TestingSessionLocal()
    return db


def override_get_current_user():
    db = TestingSessionLocal()  # create a real session, not a generator
    user = User(
        id=1,
        email='ej@example.com',
        username='Ethan-John',
        first_name='Ethan',
        last_name='Cunningham',
        role='admin',
        hashed_password=bcrypt_context.hash('testpassword'),
        phone_number='(111)-111-1111'
    )

    # Add and commit user to DB
    existing_user = db.query(User).filter(User.id == 1).first()
    if not existing_user:
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        user = existing_user  # reuse existing test user

    db.close()  # we can safely close; FastAPI won’t use this session
    return user


client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    """Automatically clean the database before and after each test."""
    # --- BEFORE the test ---
    yield
    # --- AFTER the test ---
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM training_sessions"))
        conn.execute(text("DELETE FROM users"))


@pytest.fixture
def test_user():
    db = TestingSessionLocal()
    try:
        # Reuse existing test user if already created by override_get_current_user
        user = db.query(User).filter_by(username="Ethan-John").first()
        if not user:
            user = User(
                username="Ethan-John",
                email="ej@example.com",
                first_name="Ethan",
                last_name="Cunningham",
                hashed_password=bcrypt_context.hash("testpassword"),
                role="player",
                phone_number="(111)-111-1111"
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        yield user
    finally:
        db.close()
        # Clean up the users table after each test in this module
        with engine.connect() as connection:
            connection.execute(text("DELETE FROM users;"))
            connection.commit()


@pytest.fixture
def test_training_session(test_user):
    ts = TrainingSession(
        user_id=test_user.id,
        notes="Note example",
        bowling_length=10,
        technical_balls_bowled=5,
        target_balls_bowled=5,
        practice_balls_bowled=10,
        bowling_intensity=3,
        batting_length=15,
        batting_intensity=4,
        fielding_length=20,
        fielding_intensity=5
    )
    db = TestingSessionLocal()
    db.add(ts)
    db.commit()
    yield ts
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM training_sessions;"))
        connection.commit()
