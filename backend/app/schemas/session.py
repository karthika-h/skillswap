from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, model_validator


class SessionCreate(BaseModel):
    receiver_id: int = Field(
        ...,
        description="ID of the student to request session with",
        json_schema_extra={"example": 2}
    )
    skill_id: Optional[int] = Field(
        None,
        description="ID of the skill to learn/teach",
        json_schema_extra={"example": 1}
    )
    skill_name: Optional[str] = Field(
        None,
        description="Name of the skill to learn/teach (optional if skill_id is provided)",
        json_schema_extra={"example": "Photoshop"}
    )
    day: str = Field(
        ...,
        description="Day of the session, e.g. 'Saturday'",
        json_schema_extra={"example": "Saturday"}
    )
    start_time: Optional[str] = Field(
        None,
        description="Start time in HH:MM format, e.g. '18:00'",
        json_schema_extra={"example": "18:00"}
    )
    end_time: Optional[str] = Field(
        None,
        description="End time in HH:MM format, e.g. '20:00'",
        json_schema_extra={"example": "20:00"}
    )
    start: Optional[str] = Field(
        None,
        description="Alternative start time field (HH:MM)"
    )
    end: Optional[str] = Field(
        None,
        description="Alternative end time field (HH:MM)"
    )
    message: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional note or invitation message",
        json_schema_extra={"example": "Hi! Let's do our skill swap this Saturday."}
    )

    @model_validator(mode="after")
    def validate_and_normalize_fields(self):
        # Ensure either skill_id or skill_name is present
        if not self.skill_id and not (self.skill_name and self.skill_name.strip()):
            raise ValueError("Either 'skill_id' or 'skill_name' must be provided.")
        
        # Normalize start_time
        if not self.start_time:
            if self.start:
                self.start_time = self.start
            else:
                raise ValueError("Field 'start_time' (or 'start') is required.")
        
        # Normalize end_time
        if not self.end_time:
            if self.end:
                self.end_time = self.end
            else:
                raise ValueError("Field 'end_time' (or 'end') is required.")

        return self

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "receiver_id": 2,
                "skill_id": 1,
                "day": "Saturday",
                "start_time": "18:00",
                "end_time": "20:00",
                "message": "Hi! Let's do our skill swap this Saturday."
            }
        }
    )


class SessionStatusUpdate(BaseModel):
    status: str = Field(
        ...,
        description="New status: 'accepted' or 'rejected'",
        json_schema_extra={"example": "accepted"}
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "accepted"
            }
        }
    )


class SessionResponse(BaseModel):
    id: int
    requester_id: int
    requester_name: str
    receiver_id: int
    receiver_name: str
    skill_name: str
    day: str
    start_time: str
    end_time: str
    message: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
