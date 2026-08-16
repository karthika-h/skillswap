from typing import List
from sqlalchemy.orm import Session as DBSession
from app.models.profile import Profile
from app.schemas.leaderboard import LeaderboardEntry, BadgeResponse


def get_leaderboard(db: DBSession, limit: int = 50) -> List[LeaderboardEntry]:
    """Retrieve top ranked students by points, including their earned badges."""
    profiles = (
        db.query(Profile)
        .order_by(Profile.points.desc(), Profile.average_rating.desc(), Profile.total_sessions_completed.desc())
        .limit(limit)
        .all()
    )

    leaderboard = []
    for rank, p in enumerate(profiles, start=1):
        badges = [
            BadgeResponse(
                id=ub.badge.id,
                code=ub.badge.code,
                name=ub.badge.name,
                description=ub.badge.description,
                icon_url=ub.badge.icon_url,
                awarded_at=ub.awarded_at
            )
            for ub in p.user_badges if ub.badge
        ]

        leaderboard.append(
            LeaderboardEntry(
                rank=rank,
                student_id=p.id,
                full_name=p.full_name,
                avatar_url=p.avatar_url,
                college_or_dept=p.college_or_dept,
                points=p.points,
                average_rating=round(p.average_rating, 2),
                total_sessions_completed=p.total_sessions_completed,
                badges=badges
            )
        )

    return leaderboard
