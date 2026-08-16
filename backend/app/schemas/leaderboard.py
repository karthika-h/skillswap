from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class BadgeResponse(BaseModel):
    id: int
    code: str
    name: str
    description: str
    icon_url: Optional[str] = None
    awarded_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class LeaderboardEntry(BaseModel):
    rank: int
    student_id: int
    full_name: str
    avatar_url: Optional[str] = None
    college_or_dept: Optional[str] = None
    points: int
    average_rating: float
    total_sessions_completed: int
    badges: List[BadgeResponse] = []

    model_config = ConfigDict(from_attributes=True)
