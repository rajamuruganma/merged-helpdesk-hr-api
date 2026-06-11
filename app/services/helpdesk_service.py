"""
Helpdesk Service
Handles all business logic for Helpdesk Teams, Projects, Tasks,
Project Domain Rules, and Tickets.
"""

from bson import ObjectId
from fastapi import HTTPException, status
from app.config.database import Database
from app.utils.helpers import (
    validate_object_id,
    serialize_doc,
    serialize_docs,
    get_current_timestamp,
)


class HelpdeskTeamService:
    """Service class for Helpdesk Team operations."""

    @staticmethod
    def _collection():
        return Database.get_db().helpdesk_teams

    @staticmethod
    async def create_team(team_data: dict) -> dict:
        """Create a new helpdesk team."""
        collection = HelpdeskTeamService._collection()

        # Check for duplicate team name
        existing = await collection.find_one({"name": team_data["name"]})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Helpdesk team '{team_data['name']}' already exists.",
            )

        team_data["created_at"] = get_current_timestamp()
        result = await collection.insert_one(team_data)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_all_teams() -> list:
        """Retrieve all helpdesk teams."""
        collection = HelpdeskTeamService._collection()
        cursor = collection.find().sort("created_at", -1)
        teams = await cursor.to_list(length=500)
        return serialize_docs(teams)


class ProjectService:
    """Service class for Project operations."""

    @staticmethod
    def _collection():
        return Database.get_db().projects

    @staticmethod
    async def create_project(project_data: dict) -> dict:
        """Create a new project."""
        collection = ProjectService._collection()

        # Check for duplicate project name
        existing = await collection.find_one({"name": project_data["name"]})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Project '{project_data['name']}' already exists.",
            )

        project_data["created_at"] = get_current_timestamp()
        result = await collection.insert_one(project_data)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_all_projects() -> list:
        """Retrieve all projects."""
        collection = ProjectService._collection()
        cursor = collection.find().sort("created_at", -1)
        projects = await cursor.to_list(length=500)
        return serialize_docs(projects)

    @staticmethod
    async def project_exists(project_id: str) -> bool:
        """Check if a project exists."""
        oid = validate_object_id(project_id, "project_id")
        collection = ProjectService._collection()
        project = await collection.find_one({"_id": oid})
        return project is not None


class TaskService:
    """Service class for Task operations."""

    @staticmethod
    def _collection():
        return Database.get_db().tasks

    @staticmethod
    async def create_task(task_data: dict) -> dict:
        """Create a new task. Validates that the parent project exists."""
        collection = TaskService._collection()

        # Validate project_id exists
        if not await ProjectService.project_exists(task_data["project_id"]):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{task_data['project_id']}' not found.",
            )

        task_data["created_at"] = get_current_timestamp()
        result = await collection.insert_one(task_data)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_all_tasks() -> list:
        """Retrieve all tasks."""
        collection = TaskService._collection()
        cursor = collection.find().sort("created_at", -1)
        tasks = await cursor.to_list(length=1000)
        return serialize_docs(tasks)

    @staticmethod
    async def task_exists(task_id: str) -> bool:
        """Check if a task exists."""
        oid = validate_object_id(task_id, "task_id")
        collection = TaskService._collection()
        task = await collection.find_one({"_id": oid})
        return task is not None

    @staticmethod
    async def task_belongs_to_project(task_id: str, project_id: str) -> bool:
        """Verify that a task belongs to a specific project."""
        oid = validate_object_id(task_id, "task_id")
        collection = TaskService._collection()
        task = await collection.find_one({"_id": oid})
        if task and task.get("project_id") == project_id:
            return True
        return False


class DomainRuleService:
    """Service class for Project Domain Rule operations."""

    @staticmethod
    def _collection():
        return Database.get_db().project_domain_rules

    @staticmethod
    async def create_rule(rule_data: dict) -> dict:
        """
        Create or update a project domain rule for an employee.
        If a rule already exists for the employee, it will be replaced.
        Validates that employee, projects, and tasks all exist.
        """
        collection = DomainRuleService._collection()
        employee_id = rule_data["employee_id"]

        # Validate employee exists
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )

        # Validate all project IDs exist
        for pid in rule_data.get("allowed_projects", []):
            if not await ProjectService.project_exists(pid):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Project with ID '{pid}' not found.",
                )

        # Validate all task IDs exist
        for tid in rule_data.get("allowed_tasks", []):
            if not await TaskService.task_exists(tid):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Task with ID '{tid}' not found.",
                )

        rule_data["created_at"] = get_current_timestamp()

        # Upsert: replace existing rule for the same employee
        existing = await collection.find_one({"employee_id": employee_id})
        if existing:
            await collection.replace_one({"employee_id": employee_id}, rule_data)
            updated = await collection.find_one({"employee_id": employee_id})
            return serialize_doc(updated)

        result = await collection.insert_one(rule_data)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_allowed_projects(employee_id: str) -> list:
        """
        Get the list of projects an employee is allowed to access.
        Returns full project documents for each allowed project ID.
        """
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )

        collection = DomainRuleService._collection()
        rule = await collection.find_one(
            {"employee_id": employee_id, "active": True}
        )

        if not rule or not rule.get("allowed_projects"):
            return []

        # Fetch full project details
        project_ids = [
            validate_object_id(pid, "project_id")
            for pid in rule["allowed_projects"]
        ]
        projects_collection = Database.get_db().projects
        cursor = projects_collection.find({"_id": {"$in": project_ids}})
        projects = await cursor.to_list(length=500)
        return serialize_docs(projects)

    @staticmethod
    async def get_allowed_tasks(employee_id: str, project_id: str) -> list:
        """
        Get the list of tasks an employee is allowed to access
        within a specific project.
        """
        from app.services.employee_service import EmployeeService

        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )

        if not await ProjectService.project_exists(project_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id}' not found.",
            )

        collection = DomainRuleService._collection()
        rule = await collection.find_one(
            {"employee_id": employee_id, "active": True}
        )

        if not rule:
            return []

        # Check if project is in allowed projects
        if project_id not in rule.get("allowed_projects", []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Employee '{employee_id}' does not have access to project '{project_id}'.",
            )

        # Filter tasks that belong to this project AND are in allowed_tasks
        allowed_task_ids = rule.get("allowed_tasks", [])
        if not allowed_task_ids:
            return []

        task_oids = [
            validate_object_id(tid, "task_id") for tid in allowed_task_ids
        ]
        tasks_collection = Database.get_db().tasks
        cursor = tasks_collection.find(
            {"_id": {"$in": task_oids}, "project_id": project_id}
        )
        tasks = await cursor.to_list(length=500)
        return serialize_docs(tasks)

    @staticmethod
    async def is_project_allowed(employee_id: str, project_id: str) -> bool:
        """Check if an employee is allowed to access a specific project."""
        collection = DomainRuleService._collection()
        rule = await collection.find_one(
            {"employee_id": employee_id, "active": True}
        )
        if not rule:
            return False
        return project_id in rule.get("allowed_projects", [])

    @staticmethod
    async def is_task_allowed(employee_id: str, task_id: str) -> bool:
        """Check if an employee is allowed to access a specific task."""
        collection = DomainRuleService._collection()
        rule = await collection.find_one(
            {"employee_id": employee_id, "active": True}
        )
        if not rule:
            return False
        return task_id in rule.get("allowed_tasks", [])


class TicketService:
    """Service class for Ticket operations."""

    @staticmethod
    def _collection():
        return Database.get_db().tickets

    @staticmethod
    async def create_ticket(ticket_data: dict) -> dict:
        """
        Create a new helpdesk ticket.
        Validates:
          - Employee exists
          - Project exists and is allowed for the employee
          - Task exists, belongs to the project, and is allowed for the employee
        """
        from app.services.employee_service import EmployeeService

        employee_id = ticket_data["assigned_to"]
        project_id = ticket_data["project_id"]
        task_id = ticket_data["task_id"]

        # Validate employee
        if not await EmployeeService.employee_exists(employee_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID '{employee_id}' not found.",
            )

        # Validate project exists
        if not await ProjectService.project_exists(project_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID '{project_id}' not found.",
            )

        # Validate task exists
        if not await TaskService.task_exists(task_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with ID '{task_id}' not found.",
            )

        # Validate task belongs to the specified project
        if not await TaskService.task_belongs_to_project(task_id, project_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Task '{task_id}' does not belong to project '{project_id}'.",
            )

        # Validate domain rule: project allowed
        if not await DomainRuleService.is_project_allowed(employee_id, project_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Employee '{employee_id}' is not authorized to access project '{project_id}'. "
                       f"Update domain rules to grant access.",
            )

        # Validate domain rule: task allowed
        if not await DomainRuleService.is_task_allowed(employee_id, task_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Employee '{employee_id}' is not authorized to access task '{task_id}'. "
                       f"Update domain rules to grant access.",
            )

        # Set default status and timestamps
        ticket_data["status"] = ticket_data.get("status", "open")
        now = get_current_timestamp()
        ticket_data["created_at"] = now
        ticket_data["updated_at"] = now

        collection = TicketService._collection()
        result = await collection.insert_one(ticket_data)
        created = await collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    @staticmethod
    async def get_all_tickets() -> list:
        """Retrieve all tickets."""
        collection = TicketService._collection()
        cursor = collection.find().sort("created_at", -1)
        tickets = await cursor.to_list(length=1000)
        return serialize_docs(tickets)

    @staticmethod
    async def get_ticket_by_id(ticket_id: str) -> dict:
        """Retrieve a single ticket by ID."""
        oid = validate_object_id(ticket_id, "ticket_id")
        collection = TicketService._collection()
        ticket = await collection.find_one({"_id": oid})
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID '{ticket_id}' not found.",
            )
        return serialize_doc(ticket)

    @staticmethod
    async def update_ticket_status(ticket_id: str, new_status: str) -> dict:
        """Update the status of a ticket."""
        oid = validate_object_id(ticket_id, "ticket_id")
        collection = TicketService._collection()

        ticket = await collection.find_one({"_id": oid})
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticket with ID '{ticket_id}' not found.",
            )

        await collection.update_one(
            {"_id": oid},
            {
                "$set": {
                    "status": new_status,
                    "updated_at": get_current_timestamp(),
                }
            },
        )

        updated = await collection.find_one({"_id": oid})
        return serialize_doc(updated)
