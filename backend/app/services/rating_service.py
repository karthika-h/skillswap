from datetime import datetime, timezone
from sqlalchemy.orm import Session as DBSession
from fastapi import status

from app.models.profile import Profile
from app.models.session import Session
from app.models.rating import Rating
from app.schemas.rating import RatingCreate, RatingResponse
from app.services.gamification_service import award_points, check_and_award_badges
from app.core.exceptions import APIError


def submit_rating(
    db: DBSession,
    current_profile: Profile,
    data: RatingCreate
) -> RatingResponse:
    """Submit a peer review for a completed session, recalculating stats and awarding points."""
    # 1. Fetch and validate session
    session = db.query(Session).filter(Session.id == data.session_id).first()
    if not session:
        raise APIError(
            message=f"Session with ID {data.session_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND
        )

    if session.status != "completed":
        raise APIError(
            message="Ratings can only be submitted for completed sessions.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # 2. Check user participation
    if current_profile.id not in [session.requester_id, session.receiver_id]:
        raise APIError(
            message="You were not a participant in this session.",
            status_code=status.HTTP_403_FORBIDDEN
        )

    # 3. Determine who is being rated (the other participant)
    rated_user_id = session.receiver_id if current_profile.id == session.requester_id else session.requester_id
    rated_profile = db.query(Profile).filter(Profile.id == rated_user_id).first()
    if not rated_profile:
        raise APIError(
            message="Rated student profile not found.",
            status_code=status.HTTP_404_NOT_FOUND
        )

    # 4. Check if rating already exists for this session
    existing_rating = db.query(Rating).filter(
        Rating.session_id == session.id,
        Rating.rater_id == current_profile.id
    ).first()
    if existing_rating:
        raise APIError(
            message="You have already submitted a rating for this session.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # 5. Create rating
    rating = Rating(
        session_id=session.id,
        rater_id=current_profile.id,
        rated_user_id=rated_profile.id,
        score=data.score,
        comment=data.comment.strip() if data.comment else None,
        created_at=datetime.now(timezone.utc)
    )
    db.add(rating)
    db.flush()

    # 6. Recalculate rated student's aggregate rating
    all_ratings = db.query(Rating).filter(Rating.rated_user_id == rated_profile.id).all()
    total_count = len(all_ratings)
    total_score = sum(r.score for r in all_ratings)
    rated_profile.total_ratings_count = total_count
    rated_profile.average_rating = round(total_score / total_count, 2) if total_count > 0 else 0.0

    # 7. Gamification rewards
    # Rater gets +5 points for community feedback
    award_points(db, current_profile, 5, f"Submitted review for session #{session.id}")

    # If rated 5 stars, rated student gets bonus points & badge check
    if data.score == 5:
        award_points(db, rated_profile, 10, f"Received 5-star rating for session #{session.id}")

    check_and_award_badges(db, rated_profile)

    db.commit()
    db.refresh(rating)

    return RatingResponse(
        id=rating.id,
        session_id=rating.session_id,
        rater_id=rating.rater_id,
        rater_name=current_profile.full_name,
        rated_user_id=rating.rated_user_id,
        score=rating.score,
        comment=rating.comment,
        created_at=rating.created_at
    )
