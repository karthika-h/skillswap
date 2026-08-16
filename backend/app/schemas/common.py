from pydantic import BaseModel, Field, ConfigDict


class AvailabilitySlot(BaseModel):
    day: str = Field(..., description="Day of the week, e.g. 'Saturday'")
    start: str = Field(..., description="Start time in HH:MM format, e.g. '18:00'")
    end: str = Field(..., description="End time in HH:MM format, e.g. '20:00'")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Human readable error message")
