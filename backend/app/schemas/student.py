from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from app.schemas.skill import SkillItem
from app.schemas.common import AvailabilitySlot
from app.schemas.leaderboard import BadgeResponse
from app.schemas.rating import RatingResponse


class StudentDetailResponse(BaseModel):
    id: int
    full_name: str
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    college_or_dept: Optional[str] = None
    points: int
    average_rating: float
    total_ratings_count: int
    total_sessions_completed: int
    skills_to_teach: List[SkillItem] = []
    skills_to_learn: List[SkillItem] = []
    availability: List[AvailabilitySlot] = []
    ratings_received: List[RatingResponse] = []
    badges: List[BadgeResponse] = []

    model_config = ConfigDict(from_attributes=True)
