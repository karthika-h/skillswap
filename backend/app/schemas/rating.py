from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class RatingCreate(BaseModel):
    session_id: int = Field(..., description="ID of the completed session being rated", json_schema_extra={"example": 1})
    score: int = Field(..., ge=1, le=5, description="Rating score from 1 to 5", json_schema_extra={"example": 5})
    comment: Optional[str] = Field(None, max_length=1000, description="Optional feedback comment", json_schema_extra={"example": "Great session! Explained the concepts clearly."})

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "session_id": 1,
                "score": 5,
                "comment": "Great session! Explained the concepts clearly."
            }
        }
    )


class RatingResponse(BaseModel):
    id: int
    session_id: int
    rater_id: int
    rater_name: str
    rated_user_id: int
    score: int
    comment: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
