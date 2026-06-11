"""
Helpdesk Routes
API endpoints for Teams, Projects, Tasks, Domain Rules, and Tickets.
"""

from fastapi import APIRouter
from app.schemas.helpdesk import (
    HelpdeskTeamCreate, ProjectCreate, TaskCreate,
    ProjectDomainRuleCreate, TicketCreate, TicketStatusUpdate,
)
from app.services.helpdesk_service import (
    HelpdeskTeamService, ProjectService, TaskService,
    DomainRuleService, TicketService,
)

router = APIRouter(prefix="/api/helpdesk", tags=["Helpdesk"])


# ─── Helpdesk Teams ──────────────────────────────────────────────────────────

@router.post("/teams", status_code=201, summary="Create a helpdesk team")
async def create_team(team: HelpdeskTeamCreate):
    """Create a new helpdesk team with optional domain filtering."""
    result = await HelpdeskTeamService.create_team(team.dict())
    return {"success": True, "message": "Team created", "data": result}


@router.get("/teams", summary="Get all helpdesk teams")
async def get_all_teams():
    """Retrieve all helpdesk teams."""
    teams = await HelpdeskTeamService.get_all_teams()
    return {"success": True, "count": len(teams), "data": teams}


# ─── Projects ────────────────────────────────────────────────────────────────

@router.post("/projects", status_code=201, summary="Create a project")
async def create_project(project: ProjectCreate):
    """Create a new project."""
    result = await ProjectService.create_project(project.dict())
    return {"success": True, "message": "Project created", "data": result}


@router.get("/projects", summary="Get all projects")
async def get_all_projects():
    """Retrieve all projects."""
    projects = await ProjectService.get_all_projects()
    return {"success": True, "count": len(projects), "data": projects}


# ─── Tasks ────────────────────────────────────────────────────────────────────

@router.post("/tasks", status_code=201, summary="Create a task")
async def create_task(task: TaskCreate):
    """Create a new task under a project. Validates project existence."""
    result = await TaskService.create_task(task.dict())
    return {"success": True, "message": "Task created", "data": result}


@router.get("/tasks", summary="Get all tasks")
async def get_all_tasks():
    """Retrieve all tasks."""
    tasks = await TaskService.get_all_tasks()
    return {"success": True, "count": len(tasks), "data": tasks}


# ─── Domain Rules ─────────────────────────────────────────────────────────────

@router.post("/domain-rules", status_code=201, summary="Create/update domain rule")
async def create_domain_rule(rule: ProjectDomainRuleCreate):
    """
    Create or update a project domain rule for an employee.
    Defines which projects and tasks the employee can access.
    If a rule already exists for the employee, it will be replaced.
    """
    result = await DomainRuleService.create_rule(rule.dict())
    return {"success": True, "message": "Domain rule saved", "data": result}


@router.get("/allowed-projects/{employee_id}", summary="Get allowed projects")
async def get_allowed_projects(employee_id: str):
    """
    Get all projects that an employee is authorized to access
    based on their active domain rule.
    """
    projects = await DomainRuleService.get_allowed_projects(employee_id)
    return {"success": True, "count": len(projects), "data": projects}


@router.get("/allowed-tasks/{employee_id}/{project_id}", summary="Get allowed tasks")
async def get_allowed_tasks(employee_id: str, project_id: str):
    """
    Get all tasks within a specific project that an employee is
    authorized to access based on their active domain rule.
    """
    tasks = await DomainRuleService.get_allowed_tasks(employee_id, project_id)
    return {"success": True, "count": len(tasks), "data": tasks}


# ─── Tickets ──────────────────────────────────────────────────────────────────

@router.post("/tickets", status_code=201, summary="Create a ticket")
async def create_ticket(ticket: TicketCreate):
    """
    Create a new helpdesk ticket.
    Validates that the assigned employee has domain access to
    both the specified project and task.
    Returns 403 if the employee is not authorized.
    """
    result = await TicketService.create_ticket(ticket.dict())
    return {"success": True, "message": "Ticket created", "data": result}


@router.get("/tickets", summary="Get all tickets")
async def get_all_tickets():
    """Retrieve all helpdesk tickets."""
    tickets = await TicketService.get_all_tickets()
    return {"success": True, "count": len(tickets), "data": tickets}


@router.get("/tickets/{ticket_id}", summary="Get ticket by ID")
async def get_ticket(ticket_id: str):
    """Retrieve a single ticket by ID."""
    ticket = await TicketService.get_ticket_by_id(ticket_id)
    return {"success": True, "data": ticket}


@router.put("/tickets/{ticket_id}/status", summary="Update ticket status")
async def update_ticket_status(ticket_id: str, body: TicketStatusUpdate):
    """Update the status of a helpdesk ticket."""
    result = await TicketService.update_ticket_status(ticket_id, body.status.value)
    return {"success": True, "message": "Ticket status updated", "data": result}
