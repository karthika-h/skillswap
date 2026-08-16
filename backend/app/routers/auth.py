from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.auth import SignupRequest, LoginRequest, Token
from app.schemas.common import ErrorResponse
from app.services.auth_service import signup, login

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/signup",
    response_model=Token,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student account",
    responses={
        400: {"model": ErrorResponse, "description": "Email already registered or validation error"},
        422: {"model": ErrorResponse, "description": "Input validation error"}
    }
)
def register_user(payload: SignupRequest, db: DBSession = Depends(get_db)):
    """Create a new student user and return a signed JWT token."""
    return signup(db, payload)


@router.post(
    "/login",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    summary="Login to student account",
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
        422: {"model": ErrorResponse, "description": "Input validation error"}
    }
)
def login_user(payload: LoginRequest, db: DBSession = Depends(get_db)):
    """Authenticate student credentials and return a signed JWT token."""
    return login(db, payload)
