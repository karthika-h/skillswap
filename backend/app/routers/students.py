from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.student import StudentDetailResponse
from app.schemas.common import ErrorResponse
from app.core.dependencies import get_current_user
from app.services.profile_service import get_student_details

router = APIRouter(prefix="/students", tags=["Students"])


@router.get(
    "/{student_id}",
    response_model=StudentDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get student details",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Student not found"}
    }
)
def get_student_by_id(
    student_id: int,
    db: DBSession = Depends(get_db),
    _ = Depends(get_current_user)
):
    """Retrieve another student's public profile, skills, availability, ratings, and badges."""
    return get_student_details(db, student_id)
