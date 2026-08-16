from typing import List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.leaderboard import LeaderboardEntry
from app.schemas.common import ErrorResponse
from app.core.dependencies import get_current_user
from app.services.leaderboard_service import get_leaderboard

router = APIRouter(prefix="/leaderboard", tags=["Gamification & Leaderboard"])


@router.get(
    "",
    response_model=List[LeaderboardEntry],
    status_code=status.HTTP_200_OK,
    summary="Get student leaderboard ranked by points and badges",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"}
    }
)
def fetch_leaderboard(
    limit: int = Query(50, ge=1, le=100, description="Max entries to return"),
    db: DBSession = Depends(get_db),
    _ = Depends(get_current_user)
):
    """Retrieve students ranked by accumulated skill points and display their earned badges."""
    return get_leaderboard(db, limit=limit)
