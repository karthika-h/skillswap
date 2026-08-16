from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Availability(Base):
    __tablename__ = "availabilities"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    day = Column(String(50), nullable=False)  # e.g., "Saturday", "Monday"
    start_time = Column(String(10), nullable=False)  # e.g., "18:00"
    end_time = Column(String(10), nullable=False)  # e.g., "20:00"

    profile = relationship("Profile", back_populates="availabilities")
