"""
Attendance Routes
API endpoints for employee attendance management.
"""

from fastapi import APIRouter
from app.schemas.attendance import AttendanceCheckIn, AttendanceCheckOut
from app.services.attendance_service import AttendanceService

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])


@router.post("/check-in", status_code=201, summary="Employee check-in")
async def check_in(body: AttendanceCheckIn):
    """
    Record employee check-in for today.
    - Only one check-in per day is allowed.
    - Cannot check in if on approved leave.
    """
    result = await AttendanceService.check_in(body.employee_id)
    return {"success": True, "message": "Checked in successfully", "data": result}


@router.post("/check-out", summary="Employee check-out")
async def check_out(body: AttendanceCheckOut):
    """
    Record employee check-out for today.
    - Must have checked in first.
    - Calculates total hours worked.
    """
    result = await AttendanceService.check_out(body.employee_id)
    return {"success": True, "message": "Checked out successfully", "data": result}


@router.get("/{employee_id}", summary="Get attendance history")
async def get_attendance(employee_id: str):
    """Retrieve all attendance records for an employee."""
    records = await AttendanceService.get_attendance(employee_id)
    return {"success": True, "count": len(records), "data": records}
