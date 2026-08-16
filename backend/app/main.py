from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.database import engine, Base, SessionLocal
import app.models  # Ensure all SQLAlchemy models are registered
from app.services.gamification_service import ensure_initial_badges
from app.routers import (
    auth_router,
    profile_router,
    students_router,
    matches_router,
    sessions_router,
    ratings_router,
    leaderboard_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for database initialization and cleanup."""
    # Create all database tables
    Base.metadata.create_all(bind=engine)
    
    # Ensure standard system badges are present
    db = SessionLocal()
    try:
        ensure_initial_badges(db)
    finally:
        db.close()
        
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="SkillSwap REST API - Peer-to-Peer Student Skill Swapping Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Register Custom & Global Error Handlers (formats all errors as {"error": "..."})
register_exception_handlers(app)

# Configure CORS
origins = settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else [settings.CORS_ORIGINS]
if "http://localhost:5173" not in origins:
    origins.append("http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(students_router)
app.include_router(matches_router)
app.include_router(sessions_router)
app.include_router(ratings_router)
app.include_router(leaderboard_router)


@app.get("/", tags=["Health"])
def health_check():
    """Root health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": "1.0.0",
        "documentation": "/docs"
    }
