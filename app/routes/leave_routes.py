"""
Leave Routes
API endpoints for leave request management.
"""

from fastapi import APIRouter
from app.schemas.leave import LeaveRequestCreate, LeaveApproval, LeaveRejection
from app.services.leave_service import LeaveService

router = APIRouter(prefix="/api/leaves", tags=["Leave Management"])


@router.post("", status_code=201, summary="Apply for leave")
async def create_leave(leave: LeaveRequestCreate):
    """
    Submit a new leave request.
    - Validates employee exists.
    - Checks for overlapping leave requests.
    - end_date must be >= start_date.
    """
    result = await LeaveService.create_leave_request(leave.dict())
    return {"success": True, "message": "Leave request submitted", "data": result}


@router.get("/{employee_id}", summary="Get employee leaves")
async def get_employee_leaves(employee_id: str):
    """Retrieve all leave requests for a specific employee."""
    leaves = await LeaveService.get_employee_leaves(employee_id)
    return {"success": True, "count": len(leaves), "data": leaves}


@router.put("/{leave_id}/approve", summary="Approve leave request")
async def approve_leave(leave_id: str, body: LeaveApproval):
    """
    Approve a pending leave request.
    - Validates the approver (manager) exists.
    - **Automatically creates attendance records** with status 'leave'
      for each day in the leave period.
    """
    result = await LeaveService.approve_leave(leave_id, body.approved_by)
    return {"success": True, "message": "Leave approved. Attendance updated.", "data": result}


@router.put("/{leave_id}/reject", summary="Reject leave request")
async def reject_leave(leave_id: str, body: LeaveRejection):
    """Reject a pending leave request with optional reason."""
    result = await LeaveService.reject_leave(
        leave_id, body.rejected_by, body.rejection_reason
    )
    return {"success": True, "message": "Leave rejected", "data": result}
