from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.profile import Profile
from app.schemas.rating import RatingCreate, RatingResponse
from app.schemas.common import ErrorResponse
from app.core.dependencies import get_current_profile
from app.services.rating_service import submit_rating

router = APIRouter(prefix="/ratings", tags=["Ratings & Reviews"])


@router.post(
    "",
    response_model=RatingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit rating and review for a completed session",
    responses={
        400: {"model": ErrorResponse, "description": "Session not completed or already rated"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden - not a participant"},
        404: {"model": ErrorResponse, "description": "Session not found"},
        422: {"model": ErrorResponse, "description": "Validation Error"}
    }
)
def create_rating(
    payload: RatingCreate,
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """Submit a 1 to 5 star rating with optional feedback for a completed session."""
    return submit_rating(db, current_profile, payload)
