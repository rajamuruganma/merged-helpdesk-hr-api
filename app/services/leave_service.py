"""
Leave Service
Handles leave requests with manager approval/rejection.
Approved leaves automatically update attendance records.
"""

from datetime import date, timedelta
from fastapi import HTTPException, status
from app.config.database import Database
from app.utils.helpers import (
    validate_object_id, serialize_doc, serialize_docs, get_current_timestamp, date_range,
)


class LeaveService:
    """Service class for Leave Request operations."""

    @staticmethod
    def _collection():
        return Database.get_db().leave_requests

    @staticmethod
    async def create_leave_request(leave_data: dict) -> dict:
        """Create a new leave request. Validates employee and date range."""
        from app.services.employee_service import EmployeeService

        employee_id = leave_data["employee_id"]
        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(status_code=404, detail="Employee '{}' not found.".format(employee_id))

        start_str = leave_data["start_date"]
        end_str = leave_data["end_date"]

        # Parse dates for calculation
        start = date.fromisoformat(start_str)
        end = date.fromisoformat(end_str)

        # Check for overlapping leave requests
        collection = LeaveService._collection()
        overlap = await collection.find_one({
            "employee_id": employee_id,
            "status": {"$in": ["pending", "approved"]},
            "$or": [
                {"start_date": {"$lte": end_str}, "end_date": {"$gte": start_str}},
            ],
        })
        if overlap:
            raise HTTPException(
                status_code=409,
                detail="Overlapping leave request exists for this period.",
            )

        total_days = (end - start).days + 1
        now = get_current_timestamp()
        doc = {
            "employee_id": employee_id,
            "leave_type": leave_data["leave_type"],
            "start_date": start_str,
            "end_date": end_str,
            "reason": leave_data["reason"],
            "status": "pending",
            "approved_by": None,
            "rejection_reason": None,
            "total_days": total_days,
            "created_at": now,
            "updated_at": now,
        }
        result = await collection.insert_one(doc)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_employee_leaves(employee_id: str) -> list:
        """Retrieve all leave requests for an employee."""
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(status_code=404, detail="Employee not found.")

        collection = LeaveService._collection()
        cursor = collection.find({"employee_id": employee_id}).sort("created_at", -1)
        records = await cursor.to_list(length=500)
        return serialize_docs(records)

    @staticmethod
    async def approve_leave(leave_id: str, approved_by: str) -> dict:
        """
        Approve a leave request.
        Automatically creates attendance records with 'leave' status
        for each day in the leave period.
        """
        from app.services.employee_service import EmployeeService
        from app.services.attendance_service import AttendanceService

        oid = validate_object_id(leave_id, "leave_id")
        collection = LeaveService._collection()
        leave = await collection.find_one({"_id": oid})

        if not leave:
            raise HTTPException(status_code=404, detail="Leave request not found.")
        if leave["status"] != "pending":
            raise HTTPException(
                status_code=400,
                detail="Leave is already '{}'.".format(leave['status']),
            )

        if not await EmployeeService.employee_exists(approved_by):
            raise HTTPException(
                status_code=404,
                detail="Approver '{}' not found.".format(approved_by),
            )

        now = get_current_timestamp()
        await collection.update_one(
            {"_id": oid},
            {"$set": {"status": "approved", "approved_by": approved_by, "updated_at": now}},
        )

        # Auto-update attendance for each leave day
        start = date.fromisoformat(leave["start_date"])
        end = date.fromisoformat(leave["end_date"])
        for d in date_range(start, end):
            await AttendanceService.create_leave_attendance(leave["employee_id"], d)

        updated = await collection.find_one({"_id": oid})
        return serialize_doc(updated)

    @staticmethod
    async def reject_leave(leave_id: str, rejected_by: str, rejection_reason: str = None) -> dict:
        """Reject a pending leave request."""
        from app.services.employee_service import EmployeeService

        oid = validate_object_id(leave_id, "leave_id")
        collection = LeaveService._collection()
        leave = await collection.find_one({"_id": oid})

        if not leave:
            raise HTTPException(status_code=404, detail="Leave request not found.")
        if leave["status"] != "pending":
            raise HTTPException(
                status_code=400,
                detail="Leave is already '{}'.".format(leave['status']),
            )

        if not await EmployeeService.employee_exists(rejected_by):
            raise HTTPException(
                status_code=404,
                detail="Rejector '{}' not found.".format(rejected_by),
            )

        now = get_current_timestamp()
        update = {
            "status": "rejected",
            "approved_by": rejected_by,
            "rejection_reason": rejection_reason,
            "updated_at": now,
        }
        await collection.update_one({"_id": oid}, {"$set": update})
        updated = await collection.find_one({"_id": oid})
        return serialize_doc(updated)
