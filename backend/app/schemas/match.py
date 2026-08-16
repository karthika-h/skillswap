from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from app.schemas.skill import SkillItem
from app.schemas.common import AvailabilitySlot


class MatchedStudent(BaseModel):
    student_id: int
    full_name: str
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    college_or_dept: Optional[str] = None
    match_score: float
    is_reciprocal: bool
    shared_skills: List[str] = []
    skills_they_teach_you_want: List[SkillItem] = []
    skills_you_teach_they_want: List[SkillItem] = []
    overlapping_availability: List[AvailabilitySlot] = []
    teacher_rating: float
    total_ratings_count: int

    model_config = ConfigDict(from_attributes=True)


class MatchBreakdown(BaseModel):
    reciprocal_score: float
    proficiency_score: float
    availability_score: float
    rating_score: float
    total_score: float
