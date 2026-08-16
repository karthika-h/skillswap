from typing import Generator
from fastapi import Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.core.security import decode_access_token
from app.core.exceptions import APIError
from app.models.user import User
from app.models.profile import Profile

# HTTP Bearer security scheme
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: DBSession = Depends(get_db)
) -> User:
    """Validate Bearer token and return current authenticated User model."""
    if not credentials or not credentials.credentials:
        raise APIError(
            message="Missing or invalid authentication token. Please provide Authorization: Bearer <token>",
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise APIError(
            message="Invalid or expired access token. Please login again.",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise APIError(
            message="Malformed authentication token.",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    try:
        user_id = int(user_id_str)
    except ValueError:
        raise APIError(
            message="Malformed user ID in token.",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise APIError(
            message="User account associated with this token not found.",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    return user


def get_current_profile(
    current_user: User = Depends(get_current_user),
    db: DBSession = Depends(get_db)
) -> Profile:
    """Return the profile associated with the current authenticated user."""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise APIError(
            message="Profile not found for this user.",
            status_code=status.HTTP_404_NOT_FOUND
        )
    return profile
