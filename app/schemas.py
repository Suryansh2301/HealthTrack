from datetime import datetime

from pydantic import BaseModel, Field, StrictInt, field_validator


class SymptomIn(BaseModel):
    patient_id: StrictInt = Field(ge=1)
    description: str = Field(max_length=500)
    severity: StrictInt = Field(ge=1, le=10)
    timestamp: datetime | None = None  # optional; server time is used if omitted

    @field_validator("description")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("description must not be empty")
        return v
