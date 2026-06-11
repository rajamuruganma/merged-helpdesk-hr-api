"""
Attendance Service
Handles all business logic for employee attendance tracking.
"""

from datetime import datetime, date
from bson import ObjectId
from fastapi import HTTPException, status
from app.config.database import Database
from app.utils.helpers import (
    validate_object_id, serialize_doc, serialize_docs, get_current_timestamp,
)


class AttendanceService:
    """Service class for Attendance operations."""

    @staticmethod
    def _collection():
        return Database.get_db().attendance

    @staticmethod
    async def check_in(employee_id: str) -> dict:
        """Record employee check-in for today. One check-in per day."""
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )

        collection = AttendanceService._collection()
        today = date.today().isoformat()

        existing = await collection.find_one(
            {"employee_id": employee_id, "date": today}
        )
        if existing:
            if existing.get("status") == "leave":
                raise HTTPException(
                    status_code=400,
                    detail=f"Employee is on approved leave today. Cannot check in.",
                )
            raise HTTPException(
                status_code=400,
                detail=f"Employee has already checked in today ({today}).",
            )

        now = get_current_timestamp()
        record = {
            "employee_id": employee_id,
            "date": today,
            "check_in": now.isoformat(),
            "check_out": None,
            "status": "present",
            "total_hours": None,
            "created_at": now,
            "updated_at": now,
        }
        result = await collection.insert_one(record)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def check_out(employee_id: str) -> dict:
        """Record employee check-out. Must have checked in first."""
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(
                status_code=404,
                detail=f"Employee with ID '{employee_id}' not found.",
            )

        collection = AttendanceService._collection()
        today = date.today().isoformat()
        existing = await collection.find_one(
            {"employee_id": employee_id, "date": today}
        )

        if not existing:
            raise HTTPException(status_code=400, detail="Not checked in today.")
        if existing.get("check_out"):
            raise HTTPException(status_code=400, detail="Already checked out today.")
        if existing.get("status") == "leave":
            raise HTTPException(status_code=400, detail="On leave today.")

        now = get_current_timestamp()
        check_in_time = datetime.fromisoformat(existing["check_in"])
        total_hours = round((now - check_in_time).total_seconds() / 3600, 2)

        await collection.update_one(
            {"_id": existing["_id"]},
            {"$set": {"check_out": now.isoformat(), "total_hours": total_hours, "updated_at": now}},
        )
        updated = await collection.find_one({"_id": existing["_id"]})
        return serialize_doc(updated)

    @staticmethod
    async def get_attendance(employee_id: str) -> list:
        """Retrieve all attendance records for an employee."""
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(status_code=404, detail=f"Employee not found.")

        collection = AttendanceService._collection()
        cursor = collection.find({"employee_id": employee_id}).sort("date", -1)
        records = await cursor.to_list(length=1000)
        return serialize_docs(records)

    @staticmethod
    async def create_leave_attendance(employee_id: str, leave_date: date):
        """Create/update attendance as 'leave'. Called on leave approval."""
        collection = AttendanceService._collection()
        date_str = leave_date.isoformat()
        now = get_current_timestamp()

        existing = await collection.find_one(
            {"employee_id": employee_id, "date": date_str}
        )
        if existing:
            await collection.update_one(
                {"_id": existing["_id"]},
                {"$set": {"status": "leave", "check_in": None, "check_out": None, "total_hours": None, "updated_at": now}},
            )
        else:
            await collection.insert_one({
                "employee_id": employee_id,
                "date": date_str,
                "check_in": None,
                "check_out": None,
                "status": "leave",
                "total_hours": None,
                "created_at": now,
                "updated_at": now,
            })
