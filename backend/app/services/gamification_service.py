from datetime import datetime, timezone
from sqlalchemy.orm import Session as DBSession
from app.models.profile import Profile
from app.models.gamification import PointTransaction, Badge, UserBadge


# Standard initial badges defined in system
INITIAL_BADGES = [
    {
        "code": "FIRST_SWAP",
        "name": "First Swap",
        "description": "Completed your first skill swap session!",
        "icon_url": "🎯",
        "threshold_type": "sessions_completed",
        "threshold_value": 1,
    },
    {
        "code": "PRO_TEACHER",
        "name": "Skill Pro",
        "description": "Completed 5 successful skill swap sessions!",
        "icon_url": "⭐",
        "threshold_type": "sessions_completed",
        "threshold_value": 5,
    },
    {
        "code": "MASTER_MENTOR",
        "name": "Master Mentor",
        "description": "Completed 10 successful skill swap sessions!",
        "icon_url": "👑",
        "threshold_type": "sessions_completed",
        "threshold_value": 10,
    },
    {
        "code": "FIVE_STAR_CLUB",
        "name": "5-Star Champion",
        "description": "Received a perfect 5-star review from a swap partner!",
        "icon_url": "🌟",
        "threshold_type": "perfect_rating",
        "threshold_value": 1,
    },
    {
        "code": "TOP_CONTRIBUTOR",
        "name": "Century Club",
        "description": "Earned over 100 skill points on SkillSwap!",
        "icon_url": "🏆",
        "threshold_type": "points",
        "threshold_value": 100,
    },
]


def ensure_initial_badges(db: DBSession) -> None:
    """Ensure all core badges exist in the database."""
    for badge_data in INITIAL_BADGES:
        existing = db.query(Badge).filter(Badge.code == badge_data["code"]).first()
        if not existing:
            badge = Badge(
                code=badge_data["code"],
                name=badge_data["name"],
                description=badge_data["description"],
                icon_url=badge_data["icon_url"],
                threshold_type=badge_data["threshold_type"],
                threshold_value=badge_data["threshold_value"],
            )
            db.add(badge)
    db.commit()


def award_points(db: DBSession, profile: Profile, points: int, reason: str) -> PointTransaction:
    """Award points to a student profile and record the transaction."""
    profile.points += points
    transaction = PointTransaction(
        profile_id=profile.id,
        points=points,
        reason=reason,
        created_at=datetime.now(timezone.utc)
    )
    db.add(transaction)
    db.flush()
    check_and_award_badges(db, profile)
    return transaction


def check_and_award_badges(db: DBSession, profile: Profile) -> None:
    """Evaluate if student qualifies for any new badges and award them."""
    # Ensure badges are seeded
    ensure_initial_badges(db)
    
    # Fetch all badges
    all_badges = db.query(Badge).all()
    # Fetch already earned badge IDs
    earned_badge_ids = {ub.badge_id for ub in profile.user_badges}

    for badge in all_badges:
        if badge.id in earned_badge_ids:
            continue

        qualifies = False
        if badge.threshold_type == "sessions_completed":
            if profile.total_sessions_completed >= badge.threshold_value:
                qualifies = True
        elif badge.threshold_type == "points":
            if profile.points >= badge.threshold_value:
                qualifies = True
        elif badge.threshold_type == "perfect_rating":
            # Check if any rating received has score == 5
            for r in profile.ratings_received:
                if r.score == 5:
                    qualifies = True
                    break

        if qualifies:
            user_badge = UserBadge(
                profile_id=profile.id,
                badge_id=badge.id,
                awarded_at=datetime.now(timezone.utc)
            )
            db.add(user_badge)
            earned_badge_ids.add(badge.id)

    db.flush()
