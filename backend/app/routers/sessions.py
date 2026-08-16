from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Body, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.models.profile import Profile
from app.schemas.session import SessionCreate, SessionStatusUpdate, SessionResponse
from app.schemas.common import ErrorResponse
from app.core.dependencies import get_current_profile
from app.services.session_service import (
    create_session,
    get_user_sessions,
    update_session_status,
    mark_session_completed,
)

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send a skill-swap session request",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid session request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Recipient or skill not found"},
        422: {"model": ErrorResponse, "description": "Validation Error"}
    }
)
def request_session(
    payload: SessionCreate = Body(
        ...,
        openapi_examples={
            "by_skill_id": {
                "summary": "Request by Skill ID",
                "value": {
                    "receiver_id": 2,
                    "skill_id": 1,
                    "day": "Saturday",
                    "start_time": "18:00",
                    "end_time": "20:00",
                    "message": "Hey! Would love to swap skills with you this Saturday."
                }
            },
            "by_skill_name": {
                "summary": "Request by Skill Name",
                "value": {
                    "receiver_id": 2,
                    "skill_name": "Photoshop",
                    "day": "Saturday",
                    "start_time": "18:00",
                    "end_time": "20:00",
                    "message": "Hey! Would love to swap Photoshop skills with you."
                }
            }
        }
    ),
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """Send a session invitation specifying partner, skill (skill_id or skill_name), day, and time slot."""
    return create_session(db, current_profile, payload)


@router.get(
    "",
    response_model=List[SessionResponse],
    status_code=status.HTTP_200_OK,
    summary="Get user sessions",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"}
    }
)
def list_sessions(
    status: Optional[str] = Query(
        None,
        description="Filter sessions by status: pending, accepted, rejected, completed"
    ),
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """List all sessions the student is involved in (as requester or receiver)."""
    return get_user_sessions(db, current_profile, status_filter=status)


@router.patch(
    "/{session_id}",
    response_model=SessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Accept or decline a session request",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid status update"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden - only receiver can respond"},
        404: {"model": ErrorResponse, "description": "Session not found"},
        422: {"model": ErrorResponse, "description": "Validation Error"}
    }
)
def respond_to_session(
    session_id: int,
    payload: SessionStatusUpdate = Body(
        ...,
        openapi_examples={
            "accept": {
                "summary": "Accept session",
                "value": {"status": "accepted"}
            },
            "reject": {
                "summary": "Decline session",
                "value": {"status": "rejected"}
            }
        }
    ),
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """Accept or decline an incoming session request (receiver only)."""
    return update_session_status(db, current_profile, session_id, payload.status)


@router.patch(
    "/{session_id}/complete",
    response_model=SessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Mark session as complete",
    responses={
        400: {"model": ErrorResponse, "description": "Session cannot be completed"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden - not a participant"},
        404: {"model": ErrorResponse, "description": "Session not found"}
    }
)
def complete_session(
    session_id: int,
    current_profile: Profile = Depends(get_current_profile),
    db: DBSession = Depends(get_db)
):
    """Mark an accepted session as completed and trigger gamification points."""
    return mark_session_completed(db, current_profile, session_id)
