from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session as DBSession
from sqlalchemy import or_
from fastapi import status

from app.models.profile import Profile
from app.models.skill import Skill
from app.models.session import Session
from app.schemas.session import SessionCreate, SessionResponse
from app.services.profile_service import get_or_create_skill
from app.services.gamification_service import award_points
from app.core.exceptions import APIError


def build_session_response(s: Session) -> SessionResponse:
    """Helper to convert Session model to SessionResponse schema."""
    return SessionResponse(
        id=s.id,
        requester_id=s.requester_id,
        requester_name=s.requester.full_name if s.requester else "Student",
        receiver_id=s.receiver_id,
        receiver_name=s.receiver.full_name if s.receiver else "Student",
        skill_name=s.skill.name.title() if s.skill else "",
        day=s.day,
        start_time=s.start_time,
        end_time=s.end_time,
        message=s.message,
        status=s.status,
        created_at=s.created_at,
        updated_at=s.updated_at,
        completed_at=s.completed_at
    )


def create_session(db: DBSession, current_profile: Profile, data: SessionCreate) -> SessionResponse:
    """Create and send a new skill-swap session request."""
    if current_profile.id == data.receiver_id:
        raise APIError(
            message="You cannot send a session request to yourself.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    receiver = db.query(Profile).filter(Profile.id == data.receiver_id).first()
    if not receiver:
        raise APIError(
            message=f"Receiver student with ID {data.receiver_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND
        )

    # Resolve skill by skill_id or skill_name
    skill = None
    if data.skill_id:
        skill = db.query(Skill).filter(Skill.id == data.skill_id).first()
        if not skill:
            raise APIError(
                message=f"Skill with ID {data.skill_id} was not found.",
                status_code=status.HTTP_404_NOT_FOUND
            )
    elif data.skill_name:
        skill = get_or_create_skill(db, data.skill_name)
    else:
        raise APIError(
            message="Either skill_id or skill_name must be provided.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    start_val = data.start_time or data.start
    end_val = data.end_time or data.end

    session = Session(
        requester_id=current_profile.id,
        receiver_id=receiver.id,
        skill_id=skill.id,
        day=data.day.strip().capitalize(),
        start_time=start_val.strip(),
        end_time=end_val.strip(),
        message=data.message.strip() if data.message else None,
        status="pending"
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return build_session_response(session)


def get_user_sessions(
    db: DBSession,
    current_profile: Profile,
    status_filter: Optional[str] = None
) -> List[SessionResponse]:
    """Retrieve all sessions involving current user with optional status filter."""
    query = db.query(Session).filter(
        or_(
            Session.requester_id == current_profile.id,
            Session.receiver_id == current_profile.id
        )
    )

    if status_filter:
        clean_status = status_filter.strip().lower()
        query = query.filter(Session.status == clean_status)

    sessions = query.order_by(Session.created_at.desc()).all()
    return [build_session_response(s) for s in sessions]


def update_session_status(
    db: DBSession,
    current_profile: Profile,
    session_id: int,
    new_status: str
) -> SessionResponse:
    """Accept or Decline a pending session request."""
    clean_status = new_status.strip().lower()
    if clean_status not in ["accepted", "rejected"]:
        raise APIError(
            message="Status must be either 'accepted' or 'rejected'.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    session = db.query(Session).filter(Session.id == session_id).first()
    if not session:
        raise APIError(
            message=f"Session with ID {session_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND
        )

    # Only the receiver can accept or reject an incoming request
    if session.receiver_id != current_profile.id:
        raise APIError(
            message="Only the invited recipient can accept or reject this session request.",
            status_code=status.HTTP_403_FORBIDDEN
        )

    if session.status != "pending":
        raise APIError(
            message=f"Cannot update status. Session is already '{session.status}'.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    session.status = clean_status
    session.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)

    return build_session_response(session)


def mark_session_completed(
    db: DBSession,
    current_profile: Profile,
    session_id: int
) -> SessionResponse:
    """Mark an accepted session as completed and award points to both participants."""
    session = db.query(Session).filter(Session.id == session_id).first()
    if not session:
        raise APIError(
            message=f"Session with ID {session_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND
        )

    # Must be participant
    if current_profile.id not in [session.requester_id, session.receiver_id]:
        raise APIError(
            message="You are not a participant in this session.",
            status_code=status.HTTP_403_FORBIDDEN
        )

    if session.status == "completed":
        raise APIError(
            message="Session is already marked as completed.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    if session.status != "accepted":
        raise APIError(
            message=f"Only accepted sessions can be marked as completed (current status: '{session.status}').",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    session.status = "completed"
    session.completed_at = datetime.now(timezone.utc)
    session.updated_at = datetime.now(timezone.utc)

    # Increment completed counts
    session.requester.total_sessions_completed += 1
    session.receiver.total_sessions_completed += 1

    # Award points to both participants (+20 points each)
    award_points(db, session.requester, 20, f"Completed skill swap session #{session.id}")
    award_points(db, session.receiver, 20, f"Completed skill swap session #{session.id}")

    db.commit()
    db.refresh(session)

    return build_session_response(session)
