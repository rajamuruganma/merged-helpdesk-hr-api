# Merged Helpdesk Domain and HR Attendance API

A production-ready FastAPI backend that combines the business functionality of two Odoo modules into one unified system:

- **Module 1**: Helpdesk Project Domain Management (inspired by [OCA helpdesk_mgmt_project_domain](https://github.com/OCA/helpdesk/tree/18.0/helpdesk_mgmt_project_domain))
- **Module 2**: HR Holidays & Attendance (inspired by [Odoo hr_holidays_attendance](https://github.com/odoo/odoo/tree/19.0/addons/hr_holidays_attendance))

## Project Overview

This API recreates the business workflows of both Odoo modules **from scratch**, without using the Odoo framework. It provides a unified system where:

- Employees are managed centrally
- Helpdesk tickets enforce project/task access via domain rules
- Attendance tracking handles check-in/check-out
- Leave management auto-updates attendance records on approval

## Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.7+ | Runtime |
| FastAPI | Web framework |
| MongoDB | Database |
| Motor | Async MongoDB driver |
| Pydantic | Data validation |
| Uvicorn | ASGI server |
| python-dotenv | Environment config |

## Module Analysis

### Module 1: Helpdesk Project Domain

**Original Odoo Behavior:**
- Helpdesk teams manage tickets
- Projects and tasks are linked to teams
- Domain rules restrict which employees can access which projects/tasks
- Ticket creation validates access permissions

**Our Implementation:**
- `helpdesk_teams` collection for team management
- `projects` and `tasks` collections for project hierarchy
- `project_domain_rules` enforce per-employee access control
- Ticket creation validates domain rules before allowing creation

### Module 2: HR Holidays Attendance

**Original Odoo Behavior:**
- Employees check in/out for attendance
- Leave requests go through approval workflow
- Approved leaves automatically update attendance calendar

**Our Implementation:**
- `attendance` collection with one-check-in-per-day enforcement
- `leave_requests` with pending/approved/rejected workflow
- Leave approval auto-creates attendance records with `"leave"` status

## MongoDB Setup

### Prerequisites
- MongoDB 4.4+ installed and running on `localhost:27017`

### Database
The application automatically:
1. Creates the database `merged_helpdesk_hr`
2. Creates all required collections on first use
3. Sets up indexes for data integrity

### Collections Created
| Collection | Purpose |
|-----------|---------|
| `employees` | Employee records (unique `employee_code`) |
| `helpdesk_teams` | Helpdesk team definitions |
| `projects` | Project records |
| `tasks` | Tasks linked to projects |
| `project_domain_rules` | Employee access control rules |
| `tickets` | Helpdesk tickets |
| `attendance` | Daily attendance records |
| `leave_requests` | Leave applications |

## Installation Guide

### 1. Clone/Navigate to the project
```bash
cd backend
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
# Copy the example env file
copy .env.example .env

# Edit .env if needed (defaults work with local MongoDB)
```

### 4. Start MongoDB
Ensure MongoDB is running on `localhost:27017`

### 5. Run the application
```bash
uvicorn main:app --reload
```

The API will be available at: `http://127.0.0.1:8000`

### 6. Access documentation
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## Database Schema

### Employee
```json
{
  "_id": "ObjectId",
  "employee_code": "string (unique)",
  "name": "string",
  "department": "string",
  "designation": "string",
  "manager_id": "string | null",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### HelpdeskTeam
```json
{
  "_id": "ObjectId",
  "name": "string",
  "description": "string | null",
  "domain_enabled": "boolean",
  "created_at": "datetime"
}
```

### Project
```json
{
  "_id": "ObjectId",
  "name": "string",
  "description": "string | null",
  "status": "active | archived | on_hold",
  "created_at": "datetime"
}
```

### Task
```json
{
  "_id": "ObjectId",
  "project_id": "string (ref: projects)",
  "title": "string",
  "description": "string | null",
  "status": "todo | in_progress | done | cancelled",
  "created_at": "datetime"
}
```

### ProjectDomainRule
```json
{
  "_id": "ObjectId",
  "employee_id": "string (ref: employees)",
  "allowed_projects": ["string (ref: projects)"],
  "allowed_tasks": ["string (ref: tasks)"],
  "active": "boolean",
  "created_at": "datetime"
}
```

### Ticket
```json
{
  "_id": "ObjectId",
  "title": "string",
  "description": "string | null",
  "assigned_to": "string (ref: employees)",
  "project_id": "string (ref: projects)",
  "task_id": "string (ref: tasks)",
  "priority": "low | medium | high | critical",
  "status": "open | in_progress | resolved | closed | cancelled",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Attendance
```json
{
  "_id": "ObjectId",
  "employee_id": "string (ref: employees)",
  "date": "string (YYYY-MM-DD)",
  "check_in": "string (ISO datetime) | null",
  "check_out": "string (ISO datetime) | null",
  "status": "present | leave | half_day | absent",
  "total_hours": "float | null",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### LeaveRequest
```json
{
  "_id": "ObjectId",
  "employee_id": "string (ref: employees)",
  "leave_type": "casual | sick | earned | maternity | paternity | unpaid | compensatory",
  "start_date": "string (YYYY-MM-DD)",
  "end_date": "string (YYYY-MM-DD)",
  "reason": "string",
  "status": "pending | approved | rejected | cancelled",
  "approved_by": "string | null",
  "rejection_reason": "string | null",
  "total_days": "integer",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## API Documentation

### Employees

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/employees` | Create employee |
| GET | `/api/employees` | Get all employees |
| GET | `/api/employees/{employee_id}` | Get employee by ID |

### Helpdesk Teams

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/helpdesk/teams` | Create team |
| GET | `/api/helpdesk/teams` | Get all teams |

### Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/helpdesk/projects` | Create project |
| GET | `/api/helpdesk/projects` | Get all projects |

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/helpdesk/tasks` | Create task |
| GET | `/api/helpdesk/tasks` | Get all tasks |

### Domain Rules

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/helpdesk/domain-rules` | Create/update domain rule |
| GET | `/api/helpdesk/allowed-projects/{employee_id}` | Get allowed projects |
| GET | `/api/helpdesk/allowed-tasks/{employee_id}/{project_id}` | Get allowed tasks |

### Tickets

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/helpdesk/tickets` | Create ticket (validates domain rules) |
| GET | `/api/helpdesk/tickets` | Get all tickets |
| GET | `/api/helpdesk/tickets/{ticket_id}` | Get ticket by ID |
| PUT | `/api/helpdesk/tickets/{ticket_id}/status` | Update ticket status |

### Attendance

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/attendance/check-in` | Employee check-in |
| POST | `/api/attendance/check-out` | Employee check-out |
| GET | `/api/attendance/{employee_id}` | Get attendance history |

### Leave

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/leaves` | Apply for leave |
| GET | `/api/leaves/{employee_id}` | Get employee leaves |
| PUT | `/api/leaves/{leave_id}/approve` | Approve leave (auto-updates attendance) |
| PUT | `/api/leaves/{leave_id}/reject` | Reject leave |

## Sample Requests & Responses

### 1. Create Employee
**Request:**
```http
POST /api/employees
Content-Type: application/json

{
  "employee_code": "EMP001",
  "name": "Rajesh Kumar",
  "department": "Engineering",
  "designation": "Software Engineer",
  "manager_id": null
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Employee created successfully",
  "data": {
    "_id": "665f1a2b3c4d5e6f7a8b9c0d",
    "employee_code": "EMP001",
    "name": "Rajesh Kumar",
    "department": "Engineering",
    "designation": "Software Engineer",
    "manager_id": null,
    "created_at": "2026-06-11T06:15:00.000000",
    "updated_at": "2026-06-11T06:15:00.000000"
  }
}
```

### 2. Create Project
**Request:**
```http
POST /api/helpdesk/projects
Content-Type: application/json

{
  "name": "Website Redesign",
  "description": "Complete website overhaul",
  "status": "active"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Project created",
  "data": {
    "_id": "665f1a2b3c4d5e6f7a8b9c01",
    "name": "Website Redesign",
    "description": "Complete website overhaul",
    "status": "active",
    "created_at": "2026-06-11T06:16:00.000000"
  }
}
```

### 3. Create Domain Rule
**Request:**
```http
POST /api/helpdesk/domain-rules
Content-Type: application/json

{
  "employee_id": "665f1a2b3c4d5e6f7a8b9c0d",
  "allowed_projects": ["665f1a2b3c4d5e6f7a8b9c01"],
  "allowed_tasks": ["665f1a2b3c4d5e6f7a8b9c03"],
  "active": true
}
```

### 4. Create Ticket (with domain validation)
**Request:**
```http
POST /api/helpdesk/tickets
Content-Type: application/json

{
  "title": "Server down in Building A",
  "description": "Production server unresponsive",
  "assigned_to": "665f1a2b3c4d5e6f7a8b9c0d",
  "project_id": "665f1a2b3c4d5e6f7a8b9c01",
  "task_id": "665f1a2b3c4d5e6f7a8b9c03",
  "priority": "high"
}
```

**Error Response (403 - Unauthorized project):**
```json
{
  "detail": "Employee '665f...' is not authorized to access project '665f...'. Update domain rules to grant access."
}
```

### 5. Attendance Check-In
**Request:**
```http
POST /api/attendance/check-in
Content-Type: application/json

{
  "employee_id": "665f1a2b3c4d5e6f7a8b9c0d"
}
```

**Response (201):**
```json
{
  "success": true,
  "message": "Checked in successfully",
  "data": {
    "_id": "665f1a2b3c4d5e6f7a8b9c10",
    "employee_id": "665f1a2b3c4d5e6f7a8b9c0d",
    "date": "2026-06-11",
    "check_in": "2026-06-11T06:20:00.000000",
    "check_out": null,
    "status": "present",
    "total_hours": null,
    "created_at": "2026-06-11T06:20:00.000000",
    "updated_at": "2026-06-11T06:20:00.000000"
  }
}
```

### 6. Apply Leave
**Request:**
```http
POST /api/leaves
Content-Type: application/json

{
  "employee_id": "665f1a2b3c4d5e6f7a8b9c0d",
  "leave_type": "casual",
  "start_date": "2026-06-15",
  "end_date": "2026-06-17",
  "reason": "Family function"
}
```

### 7. Approve Leave (Auto-updates attendance)
**Request:**
```http
PUT /api/leaves/{leave_id}/approve
Content-Type: application/json

{
  "approved_by": "665f1a2b3c4d5e6f7a8b9c0e"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Leave approved. Attendance updated.",
  "data": {
    "_id": "665f1a2b3c4d5e6f7a8b9c20",
    "employee_id": "665f1a2b3c4d5e6f7a8b9c0d",
    "leave_type": "casual",
    "start_date": "2026-06-15",
    "end_date": "2026-06-17",
    "reason": "Family function",
    "status": "approved",
    "approved_by": "665f1a2b3c4d5e6f7a8b9c0e",
    "total_days": 3,
    "created_at": "2026-06-11T06:22:00.000000",
    "updated_at": "2026-06-11T06:25:00.000000"
  }
}
```

## Postman Testing Steps

### Step 1: Create Manager
```
POST http://127.0.0.1:8000/api/employees
Body: {"employee_code": "MGR001", "name": "Priya Sharma", "department": "Engineering", "designation": "Manager"}
Save: MANAGER_ID from response._id
```

### Step 2: Create Employee
```
POST http://127.0.0.1:8000/api/employees
Body: {"employee_code": "EMP001", "name": "Rajesh Kumar", "department": "Engineering", "designation": "Developer", "manager_id": "{{MANAGER_ID}}"}
Save: EMPLOYEE_ID from response._id
```

### Step 3: Create Helpdesk Team
```
POST http://127.0.0.1:8000/api/helpdesk/teams
Body: {"name": "IT Support", "description": "IT tickets", "domain_enabled": true}
```

### Step 4: Create Project
```
POST http://127.0.0.1:8000/api/helpdesk/projects
Body: {"name": "Website Redesign", "description": "Overhaul", "status": "active"}
Save: PROJECT_ID
```

### Step 5: Create Task
```
POST http://127.0.0.1:8000/api/helpdesk/tasks
Body: {"project_id": "{{PROJECT_ID}}", "title": "Design homepage", "description": "Mockup", "status": "todo"}
Save: TASK_ID
```

### Step 6: Create Domain Rule
```
POST http://127.0.0.1:8000/api/helpdesk/domain-rules
Body: {"employee_id": "{{EMPLOYEE_ID}}", "allowed_projects": ["{{PROJECT_ID}}"], "allowed_tasks": ["{{TASK_ID}}"], "active": true}
```

### Step 7: Verify Allowed Projects
```
GET http://127.0.0.1:8000/api/helpdesk/allowed-projects/{{EMPLOYEE_ID}}
```

### Step 8: Create Ticket
```
POST http://127.0.0.1:8000/api/helpdesk/tickets
Body: {"title": "Bug fix", "description": "Fix issue", "assigned_to": "{{EMPLOYEE_ID}}", "project_id": "{{PROJECT_ID}}", "task_id": "{{TASK_ID}}", "priority": "high"}
Save: TICKET_ID
```

### Step 9: Check-In
```
POST http://127.0.0.1:8000/api/attendance/check-in
Body: {"employee_id": "{{EMPLOYEE_ID}}"}
```

### Step 10: Check-Out
```
POST http://127.0.0.1:8000/api/attendance/check-out
Body: {"employee_id": "{{EMPLOYEE_ID}}"}
```

### Step 11: Apply Leave
```
POST http://127.0.0.1:8000/api/leaves
Body: {"employee_id": "{{EMPLOYEE_ID}}", "leave_type": "casual", "start_date": "2026-06-15", "end_date": "2026-06-17", "reason": "Family function"}
Save: LEAVE_ID
```

### Step 12: Approve Leave
```
PUT http://127.0.0.1:8000/api/leaves/{{LEAVE_ID}}/approve
Body: {"approved_by": "{{MANAGER_ID}}"}
```

### Step 13: Verify Attendance Updated
```
GET http://127.0.0.1:8000/api/attendance/{{EMPLOYEE_ID}}
Verify: dates 2026-06-15, 16, 17 show status "leave"
```

## Workflow Explanation

```
Employee Created (POST /api/employees)
        |
        v
Attendance Check-In (POST /api/attendance/check-in)
        |
        v
Domain Rule Created (POST /api/helpdesk/domain-rules)
  - Defines allowed projects/tasks per employee
        |
        v
Employee works on Helpdesk Ticket
  - System validates project access via domain rules
  - System validates task access via domain rules
  - Returns 403 if unauthorized
        |
        v
Ticket Created (POST /api/helpdesk/tickets)
  - Only if domain rule allows the project + task
        |
        v
Employee Applies Leave (POST /api/leaves)
  - Status: "pending"
        |
        v
Manager Approves Leave (PUT /api/leaves/{id}/approve)
  - Status changes to "approved"
  - Attendance auto-updated for each leave day
  - Each day gets status: "leave"
        |
        v
Attendance Records Show Leave
  - GET /api/attendance/{employee_id}
  - Leave dates appear with status: "leave"
```

## Validation Rules

| Rule | Endpoint | Error Code |
|------|----------|------------|
| Duplicate employee_code | POST /api/employees | 409 |
| Invalid ObjectId format | Any endpoint with IDs | 400 |
| Employee not found | Multiple | 404 |
| One check-in per day | POST /api/attendance/check-in | 400 |
| Check-in before check-out | POST /api/attendance/check-out | 400 |
| Unauthorized project access | POST /api/helpdesk/tickets | 403 |
| Unauthorized task access | POST /api/helpdesk/tickets | 403 |
| Task must belong to project | POST /api/helpdesk/tickets | 400 |
| Overlapping leave dates | POST /api/leaves | 409 |
| Leave already processed | PUT /api/leaves/{id}/approve | 400 |
| end_date >= start_date | POST /api/leaves | 422 |

## Project Structure

```
backend/
|
+-- main.py                          # FastAPI application entry point
+-- requirements.txt                 # Python dependencies
+-- .env                             # Environment variables
+-- .env.example                     # Environment template
+-- README.md                        # This file
|
+-- app/
    +-- __init__.py
    +-- config/
    |   +-- __init__.py
    |   +-- database.py              # MongoDB connection & indexes
    +-- models/
    |   +-- __init__.py
    +-- schemas/
    |   +-- __init__.py
    |   +-- employee.py              # Employee request/response schemas
    |   +-- helpdesk.py              # Team/Project/Task/Ticket schemas
    |   +-- attendance.py            # Attendance schemas
    |   +-- leave.py                 # Leave request schemas
    +-- routes/
    |   +-- __init__.py
    |   +-- employee_routes.py       # Employee API endpoints
    |   +-- helpdesk_routes.py       # Helpdesk API endpoints
    |   +-- attendance_routes.py     # Attendance API endpoints
    |   +-- leave_routes.py          # Leave API endpoints
    +-- services/
    |   +-- __init__.py
    |   +-- employee_service.py      # Employee business logic
    |   +-- helpdesk_service.py      # Helpdesk business logic
    |   +-- attendance_service.py    # Attendance business logic
    |   +-- leave_service.py         # Leave business logic
    +-- utils/
        +-- __init__.py
        +-- helpers.py               # Shared utilities
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `DATABASE_NAME` | `merged_helpdesk_hr` | Database name |

## Run Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload

# Start on a specific port
uvicorn main:app --reload --port 8000
```

## License

This project is built for educational/assessment purposes, recreating business workflows inspired by open-source Odoo modules without using the Odoo framework.
