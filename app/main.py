from fastapi import Depends, FastAPI

from .database import SessionLocal, engine
from .models import Base
from .routers import auth, training_session, users

app = FastAPI()

# Create database tables if they don't exist
Base.metadata.create_all(bind=engine)


# --- Database dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- Routers ---
app.include_router(auth.router, dependencies=[Depends(get_db)])
# app.include_router(admin.router)
app.include_router(users.router, dependencies=[Depends(get_db)])
app.include_router(training_session.router, dependencies=[Depends(get_db)])


@app.get('/healthy')
def health_check():
    return {'status': 'Healthy'}
