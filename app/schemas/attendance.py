"""
Attendance Pydantic Schemas (Pydantic v1)
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class AttendanceStatus(str, Enum):
    PRESENT = "present"
    LEAVE = "leave"
    HALF_DAY = "half_day"
    ABSENT = "absent"


class AttendanceCheckIn(BaseModel):
    employee_id: str = Field(..., description="Employee ObjectId")


class AttendanceCheckOut(BaseModel):
    employee_id: str = Field(..., description="Employee ObjectId")


class AttendanceResponse(BaseModel):
    id: str = Field(..., alias="_id")
    employee_id: str
    date: str
    check_in: Optional[str] = None
    check_out: Optional[str] = None
    status: str
    total_hours: Optional[float] = None
    created_at: str
    updated_at: str

    class Config:
        allow_population_by_field_name = True
