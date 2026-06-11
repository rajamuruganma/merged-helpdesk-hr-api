"""
Employee Pydantic Schemas (Pydantic v1)
"""

from pydantic import BaseModel, Field
from typing import Optional


class EmployeeCreate(BaseModel):
    employee_code: str = Field(..., min_length=1, max_length=20, description="Unique employee code")
    name: str = Field(..., min_length=1, max_length=100, description="Full name")
    department: str = Field(..., min_length=1, max_length=50, description="Department")
    designation: str = Field(..., min_length=1, max_length=50, description="Designation")
    manager_id: Optional[str] = Field(None, description="Manager employee ObjectId")


class EmployeeResponse(BaseModel):
    id: str = Field(..., alias="_id")
    employee_code: str
    name: str
    department: str
    designation: str
    manager_id: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        allow_population_by_field_name = True
