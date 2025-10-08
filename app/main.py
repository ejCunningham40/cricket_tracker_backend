from fastapi import FastAPI

from .database import engine
from .models import Base
from .routers import admin, auth, items, users

app = FastAPI()

# Create database tables if they don't exist. Won't modify existing tables.
Base.metadata.create_all(bind=engine)


@app.get('/healthy')
def health_check():
    """
    API endpoint health check.
    :return: Healthy status if endpoints are being hit.
    """
    return {'status': 'Healthy'}


app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(users.router)

# Include other model routers here
app.include_router(items.router)
