from app.models.production import Production, ProductionMember, Task, TaskComment  # noqa: F401
from app.models.booking import Booking, BookingStatusHistory, AvailabilitySlot 
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.routers import dev
from app.routers import auth, dev, users
from app.core.config import settings
from app.routers import admin, auth, categories, dev, users
from app.database.session import Base, engine, get_db
import app.models  # noqa: F401
from app.routers import productions, availability, bookings
from app.routers import talent

from pathlib import Path 
from fastapi.staticfiles import StaticFiles 
from app.routers import photos 


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)

app.include_router(productions.router)
app.include_router(productions.tasks_router)
app.include_router(productions.misc_router)
app.include_router(availability.router)
app.include_router(bookings.router)
app.include_router(talent.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(categories.router)
app.include_router(dev.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
feature/auth-setup
app.include_router(dev.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(dev.router)


app.include_router(talent.router)

Path("uploads").mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(photos.router)
main

@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}
