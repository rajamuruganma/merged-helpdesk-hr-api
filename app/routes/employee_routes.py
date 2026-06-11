"""
Employee Routes
API endpoints for employee management.
"""

from fastapi import APIRouter
from app.schemas.employee import EmployeeCreate
from app.services.employee_service import EmployeeService

router = APIRouter(prefix="/api/employees", tags=["Employees"])


@router.post("", status_code=201, summary="Create a new employee")
async def create_employee(employee: EmployeeCreate):
    """
    Create a new employee record.

    - **employee_code**: Must be unique across the system.
    - **manager_id**: Optional. Must reference an existing employee.
    """
    result = await EmployeeService.create_employee(employee.dict())
    return {"success": True, "message": "Employee created successfully", "data": result}


@router.get("", summary="Get all employees")
async def get_all_employees():
    """Retrieve all employees sorted by creation date (newest first)."""
    employees = await EmployeeService.get_all_employees()
    return {"success": True, "count": len(employees), "data": employees}


@router.get("/{employee_id}", summary="Get employee by ID")
async def get_employee(employee_id: str):
    """Retrieve a single employee by their MongoDB ObjectId."""
    employee = await EmployeeService.get_employee_by_id(employee_id)
    return {"success": True, "data": employee}
