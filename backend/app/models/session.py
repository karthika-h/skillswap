from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    requester_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    receiver_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Time slot details
    day = Column(String(50), nullable=False)
    start_time = Column(String(10), nullable=False)
    end_time = Column(String(10), nullable=False)
    
    message = Column(Text, nullable=True)
    
    # Status: pending, accepted, rejected, completed, cancelled
    status = Column(String(50), nullable=False, default="pending", index=True)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    requester = relationship("Profile", foreign_keys=[requester_id], back_populates="requested_sessions")
    receiver = relationship("Profile", foreign_keys=[receiver_id], back_populates="received_sessions")
    skill = relationship("Skill", back_populates="sessions")
    ratings = relationship("Rating", back_populates="session", cascade="all, delete-orphan")
