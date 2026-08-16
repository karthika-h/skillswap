from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class SkillBase(BaseModel):
    name: str = Field(..., description="Skill name, e.g. 'Python'")
    proficiency: str = Field("Intermediate", description="Proficiency level: Beginner, Intermediate, Advanced, Expert")


class SkillItem(BaseModel):
    name: str
    proficiency: str = "Intermediate"

    model_config = ConfigDict(from_attributes=True)


class SkillResponse(BaseModel):
    id: int
    name: str
    category: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
