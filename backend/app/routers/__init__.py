from app.routers.auth import router as auth_router
from app.routers.profile import router as profile_router
from app.routers.students import router as students_router
from app.routers.matches import router as matches_router
from app.routers.sessions import router as sessions_router
from app.routers.ratings import router as ratings_router
from app.routers.leaderboard import router as leaderboard_router

__all__ = [
    "auth_router",
    "profile_router",
    "students_router",
    "matches_router",
    "sessions_router",
    "ratings_router",
    "leaderboard_router",
]
