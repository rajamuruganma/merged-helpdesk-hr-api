"""
Leave Request Pydantic Schemas (Pydantic v1)
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from enum import Enum


class LeaveType(str, Enum):
    CASUAL = "casual"
    SICK = "sick"
    EARNED = "earned"
    MATERNITY = "maternity"
    PATERNITY = "paternity"
    UNPAID = "unpaid"
    COMPENSATORY = "compensatory"


class LeaveStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class LeaveRequestCreate(BaseModel):
    employee_id: str = Field(..., description="Employee ObjectId")
    leave_type: LeaveType
    start_date: str = Field(..., description="Start date YYYY-MM-DD")
    end_date: str = Field(..., description="End date YYYY-MM-DD")
    reason: str = Field(..., min_length=1, max_length=500)

    @validator("end_date")
    def validate_end_date(cls, v, values):
        if "start_date" in values and v < values["start_date"]:
            raise ValueError("end_date must be on or after start_date")
        return v


class LeaveApproval(BaseModel):
    approved_by: str = Field(..., description="Manager ObjectId")


class LeaveRejection(BaseModel):
    rejected_by: str = Field(..., description="Manager ObjectId")
    rejection_reason: Optional[str] = Field(None, max_length=500)


class LeaveRequestResponse(BaseModel):
    id: str = Field(..., alias="_id")
    employee_id: str
    leave_type: str
    start_date: str
    end_date: str
    reason: str
    status: str
    approved_by: Optional[str] = None
    rejection_reason: Optional[str] = None
    total_days: int
    created_at: str
    updated_at: str

    class Config:
        allow_population_by_field_name = True
