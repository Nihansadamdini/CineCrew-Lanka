from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

import app.models  # noqa: F401  (loads all models)
from app.core.config import settings
from app.database.session import get_db
from app.routers import (
    admin,
    auth,
    availability,
    bookings,
    categories,
    dev,
    photos,
    productions,
    talent,
    users,
)

# Tables are created ONLY by Alembic (alembic upgrade head). Do not use create_all here.

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 feature/auth-setup

# auth and users
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(categories.router)

# productions, bookings, talent
app.include_router(productions.router)
app.include_router(productions.tasks_router)
app.include_router(productions.misc_router)
app.include_router(availability.router)
app.include_router(bookings.router)
app.include_router(talent.router)


main

# photos
Path("uploads").mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(photos.router)
feature/auth-setup

# development helpers (remove before the final submission)
app.include_router(dev.router)


 main

@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}