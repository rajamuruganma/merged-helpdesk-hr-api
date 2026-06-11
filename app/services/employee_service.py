"""
Employee Service
Handles all business logic for employee management.
"""

from bson import ObjectId
from fastapi import HTTPException, status
from app.config.database import Database
from app.utils.helpers import validate_object_id, serialize_doc, serialize_docs, get_current_timestamp


class EmployeeService:
    """Service class for Employee CRUD operations."""

    @staticmethod
    def _collection():
        """Get the employees collection."""
        return Database.get_db().employees

    @staticmethod
    async def create_employee(employee_data: dict) -> dict:
        """
        Create a new employee.
        Validates unique employee_code and optional manager_id reference.
        """
        collection = EmployeeService._collection()

        # Check for duplicate employee_code
        existing = await collection.find_one(
            {"employee_code": employee_data["employee_code"]}
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Employee with code '{employee_data['employee_code']}' already exists.",
            )

        # Validate manager_id if provided
        if employee_data.get("manager_id"):
            manager_oid = validate_object_id(employee_data["manager_id"], "manager_id")
            manager = await collection.find_one({"_id": manager_oid})
            if not manager:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Manager with ID '{employee_data['manager_id']}' not found.",
                )

        # Add timestamps
        now = get_current_timestamp()
        employee_data["created_at"] = now
        employee_data["updated_at"] = now

        result = await collection.insert_one(employee_data)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_all_employees() -> list:
        """Retrieve all employees."""
        collection = EmployeeService._collection()
        cursor = collection.find().sort("created_at", -1)
        employees = await cursor.to_list(length=1000)
        return serialize_docs(employees)

    @staticmethod
    async def get_employee_by_id(employee_id: str) -> dict:
        """Retrieve a single employee by ID."""
        oid = validate_object_id(employee_id, "employee_id")
        collection = EmployeeService._collection()
        employee = await collection.find_one({"_id": oid})
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )
        return serialize_doc(employee)

    @staticmethod
    async def employee_exists(employee_id: str) -> bool:
        """Check if an employee exists by ID."""
        oid = validate_object_id(employee_id, "employee_id")
        collection = EmployeeService._collection()
        employee = await collection.find_one({"_id": oid})
        return employee is not None
