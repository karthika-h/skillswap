from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.skill import SkillItem
from app.schemas.common import AvailabilitySlot
from app.schemas.leaderboard import BadgeResponse


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=150, json_schema_extra={"example": "Alex Chen"})
    bio: Optional[str] = Field(None, json_schema_extra={"example": "CS Junior passionate about Python backend systems."})
    avatar_url: Optional[str] = Field(None, json_schema_extra={"example": "https://api.dicebear.com/7.x/avataaars/svg?seed=Alex"})
    college_or_dept: Optional[str] = Field(None, json_schema_extra={"example": "Computer Science"})
    skills_to_teach: Optional[List[SkillItem]] = Field(
        None,
        json_schema_extra={
            "example": [
                {"name": "Python", "proficiency": "Advanced"},
                {"name": "Data Structures", "proficiency": "Intermediate"}
            ]
        }
    )
    skills_to_learn: Optional[List[SkillItem]] = Field(
        None,
        json_schema_extra={
            "example": [
                {"name": "Photoshop", "proficiency": "Intermediate"}
            ]
        }
    )
    availability: Optional[List[AvailabilitySlot]] = Field(
        None,
        json_schema_extra={
            "example": [
                {"day": "Saturday", "start": "18:00", "end": "20:00"},
                {"day": "Sunday", "start": "14:00", "end": "16:00"}
            ]
        }
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "full_name": "Alex Chen",
                "bio": "CS Junior passionate about Python backend systems.",
                "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=Alex",
                "college_or_dept": "Computer Science",
                "skills_to_teach": [
                    {"name": "Python", "proficiency": "Advanced"}
                ],
                "skills_to_learn": [
                    {"name": "Photoshop", "proficiency": "Intermediate"}
                ],
                "availability": [
                    {"day": "Saturday", "start": "18:00", "end": "20:00"}
                ]
            }
        }
    )


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    email: str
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
    badges: List[BadgeResponse] = []

    model_config = ConfigDict(from_attributes=True)
