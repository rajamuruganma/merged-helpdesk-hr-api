"""
Utility helpers for the application.
"""

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException, status
from datetime import datetime, date


def validate_object_id(id_str: str, field_name: str = "ID") -> ObjectId:
    """
    Validate and convert a string to a BSON ObjectId.
    Raises HTTPException 400 if the format is invalid.
    """
    try:
        return ObjectId(id_str)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name} format: '{id_str}'. Must be a 24-character hex string.",
        )


def serialize_doc(doc: dict) -> dict:
    """
    Convert a MongoDB document to a JSON-serializable dictionary.
    Converts ObjectId fields to strings and datetime fields appropriately.
    """
    if doc is None:
        return None

    serialized = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            serialized[key] = str(value)
        elif isinstance(value, datetime):
            serialized[key] = value.isoformat()
        elif isinstance(value, date):
            serialized[key] = value.isoformat()
        elif isinstance(value, list):
            serialized[key] = [
                str(v) if isinstance(v, ObjectId) else v for v in value
            ]
        else:
            serialized[key] = value
    return serialized


def serialize_docs(docs: list) -> list:
    """Serialize a list of MongoDB documents."""
    return [serialize_doc(doc) for doc in docs]


def get_current_timestamp() -> datetime:
    """Return current UTC timestamp."""
    return datetime.utcnow()


def date_range(start_date: date, end_date: date) -> list:
    """
    Generate a list of dates between start_date and end_date (inclusive).
    Used for creating attendance records during approved leave periods.
    """
    from datetime import timedelta

    dates = []
    current = start_date
    while current <= end_date:
        dates.append(current)
        current += timedelta(days=1)
    return dates
