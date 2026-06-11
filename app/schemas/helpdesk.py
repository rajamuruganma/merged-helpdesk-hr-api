"""
Helpdesk Pydantic Schemas (Pydantic v1)
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    ON_HOLD = "on_hold"


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    CANCELLED = "cancelled"


# ─── Helpdesk Team ───────────────────────────────────────────────────────────

class HelpdeskTeamCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    domain_enabled: bool = True


class HelpdeskTeamResponse(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    description: Optional[str] = None
    domain_enabled: bool
    created_at: str

    class Config:
        allow_population_by_field_name = True


# ─── Project ─────────────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    status: ProjectStatus = ProjectStatus.ACTIVE


class ProjectResponse(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    description: Optional[str] = None
    status: str
    created_at: str

    class Config:
        allow_population_by_field_name = True


# ─── Task ─────────────────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    project_id: str = Field(..., description="Parent project ObjectId")
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: TaskStatus = TaskStatus.TODO


class TaskResponse(BaseModel):
    id: str = Field(..., alias="_id")
    project_id: str
    title: str
    description: Optional[str] = None
    status: str
    created_at: str

    class Config:
        allow_population_by_field_name = True


# ─── Project Domain Rule ─────────────────────────────────────────────────────

class ProjectDomainRuleCreate(BaseModel):
    employee_id: str = Field(..., description="Employee ObjectId")
    allowed_projects: List[str] = Field(..., description="Allowed project ObjectIds")
    allowed_tasks: List[str] = Field(default_factory=list, description="Allowed task ObjectIds")
    active: bool = True


class ProjectDomainRuleResponse(BaseModel):
    id: str = Field(..., alias="_id")
    employee_id: str
    allowed_projects: List[str]
    allowed_tasks: List[str]
    active: bool
    created_at: str

    class Config:
        allow_population_by_field_name = True


# ─── Ticket ──────────────────────────────────────────────────────────────────

class TicketCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    assigned_to: str = Field(..., description="Assigned employee ObjectId")
    project_id: str = Field(..., description="Project ObjectId")
    task_id: str = Field(..., description="Task ObjectId")
    priority: TicketPriority = TicketPriority.MEDIUM


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketResponse(BaseModel):
    id: str = Field(..., alias="_id")
    title: str
    description: Optional[str] = None
    assigned_to: str
    project_id: str
    task_id: str
    priority: str
    status: str
    created_at: str
    updated_at: str

    class Config:
        allow_population_by_field_name = True
