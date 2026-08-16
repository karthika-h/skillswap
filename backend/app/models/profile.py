from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    bio = Column(Text, nullable=True)
    avatar_url = Column(String(500), nullable=True)
    college_or_dept = Column(String(150), nullable=True)
    
    # Aggregated Stats & Gamification
    points = Column(Integer, default=0, nullable=False)
    average_rating = Column(Float, default=0.0, nullable=False)
    total_ratings_count = Column(Integer, default=0, nullable=False)
    total_sessions_completed = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="profile")
    teaching_skills = relationship("TeachingSkill", back_populates="profile", cascade="all, delete-orphan")
    learning_skills = relationship("LearningSkill", back_populates="profile", cascade="all, delete-orphan")
    availabilities = relationship("Availability", back_populates="profile", cascade="all, delete-orphan")
    
    # Sessions
    requested_sessions = relationship(
        "Session",
        foreign_keys="[Session.requester_id]",
        back_populates="requester",
        cascade="all, delete-orphan"
    )
    received_sessions = relationship(
        "Session",
        foreign_keys="[Session.receiver_id]",
        back_populates="receiver",
        cascade="all, delete-orphan"
    )

    # Ratings
    ratings_given = relationship(
        "Rating",
        foreign_keys="[Rating.rater_id]",
        back_populates="rater"
    )
    ratings_received = relationship(
        "Rating",
        foreign_keys="[Rating.rated_user_id]",
        back_populates="rated_user"
    )

    # Gamification
    point_transactions = relationship("PointTransaction", back_populates="profile", cascade="all, delete-orphan")
    user_badges = relationship("UserBadge", back_populates="profile", cascade="all, delete-orphan")
