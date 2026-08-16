from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.profile import Profile
from app.schemas.match import MatchedStudent
from app.schemas.common import ErrorResponse
from app.core.dependencies import get_current_profile
from app.services.match_service import find_matches_for_profile

router = APIRouter(prefix="/matches", tags=["Matching"])


@router.get(
    "",
    response_model=List[MatchedStudent],
    status_code=status.HTTP_200_OK,
    summary="Get smart reciprocal skill matches",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"}
    }
)
def get_skill_matches(
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """
    Get ranked skill matches using rule-based scoring:
    - Reciprocal skill match (highest priority)
    - One-way skill match
    - Proficiency compatibility
    - Availability overlap
    - Teacher rating
    """
    return find_matches_for_profile(db, current_profile)
