"""
Database Configuration Module
Handles MongoDB connection using Motor (async driver).
"""

import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "merged_helpdesk_hr")


class Database:
    """Singleton MongoDB connection manager."""

    client: AsyncIOMotorClient = None
    db = None

    @classmethod
    async def connect(cls):
        """Establish connection to MongoDB."""
        cls.client = AsyncIOMotorClient(MONGO_URI)
        cls.db = cls.client[DATABASE_NAME]
        print("[OK] Connected to MongoDB: {}".format(DATABASE_NAME))

        # Create indexes for data integrity and performance
        await cls._create_indexes()

    @classmethod
    async def disconnect(cls):
        """Close MongoDB connection."""
        if cls.client:
            cls.client.close()
            print("[CLOSED] Disconnected from MongoDB")

    @classmethod
    async def _create_indexes(cls):
        """Create unique and performance indexes on collections."""
        try:
            # Drop existing indexes first to avoid conflicts with stale data
            collections = ["employees", "attendance", "project_domain_rules",
                           "tickets", "leave_requests"]
            for col_name in collections:
                try:
                    await cls.db[col_name].drop_indexes()
                except Exception:
                    pass

            # Employee: unique employee_code
            await cls.db.employees.create_index("employee_code", unique=True, sparse=True)

            # Attendance: compound index (employee_id + date) for one check-in per day
            await cls.db.attendance.create_index(
                [("employee_id", 1), ("date", 1)], unique=True
            )

            # Domain rules: index on employee_id for fast lookups
            await cls.db.project_domain_rules.create_index("employee_id")

            # Tickets: index on assigned_to and status
            await cls.db.tickets.create_index("assigned_to")
            await cls.db.tickets.create_index("status")

            # Leave requests: index on employee_id
            await cls.db.leave_requests.create_index("employee_id")

            print("[OK] Database indexes created")
        except Exception as e:
            print("[WARN] Index creation warning: {}".format(str(e)))

    @classmethod
    def get_db(cls):
        """Return the database instance."""
        return cls.db
