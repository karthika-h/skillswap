from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.user import User
from app.models.profile import Profile
from app.schemas.profile import ProfileResponse, ProfileUpdate
from app.schemas.common import ErrorResponse
from app.core.dependencies import get_current_user, get_current_profile
from app.services.profile_service import build_profile_response, update_profile

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get(
    "/me",
    response_model=ProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current student profile",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Profile not found"}
    }
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    current_profile: Profile = Depends(get_current_profile)
):
    """Retrieve logged-in student profile, including teaching/learning skills and availability."""
    return build_profile_response(current_profile, current_user.email)


@router.put(
    "/me",
    response_model=ProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Update current student profile",
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        422: {"model": ErrorResponse, "description": "Validation Error"}
    }
)
def update_my_profile(
    payload: ProfileUpdate,
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """Update profile details, skills to teach, skills to learn, and availability schedule."""
    return update_profile(db, current_profile, payload)
