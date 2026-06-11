"""
Merged Helpdesk Domain and HR Attendance API
=============================================

A production-ready FastAPI backend combining:
  - Helpdesk Project Domain Management (inspired by OCA helpdesk_mgmt_project_domain)
  - HR Holidays & Attendance Management (inspired by Odoo hr_holidays_attendance)

Tech Stack: Python, FastAPI, MongoDB (Motor), Pydantic
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.database import Database
from app.routes.employee_routes import router as employee_router
from app.routes.helpdesk_routes import router as helpdesk_router
from app.routes.attendance_routes import router as attendance_router
from app.routes.leave_routes import router as leave_router


# ─── FastAPI App ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="Merged Helpdesk Domain & HR Attendance API",
    description=(
        "A unified backend API merging Helpdesk Project Domain Management "
        "and HR Holidays/Attendance workflows. Built with FastAPI + MongoDB."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# ─── Startup / Shutdown Events ───────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    """Connect to MongoDB on startup."""
    await Database.connect()


@app.on_event("shutdown")
async def shutdown_event():
    """Disconnect from MongoDB on shutdown."""
    await Database.disconnect()


# ─── CORS Middleware ──────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Global Exception Handler ────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler for unhandled errors."""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "detail": str(exc),
        },
    )


# ─── Register Routers ────────────────────────────────────────────────────────

app.include_router(employee_router)
app.include_router(helpdesk_router)
app.include_router(attendance_router)
app.include_router(leave_router)


# ─── Root Endpoint ───────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    """API health check and welcome endpoint."""
    return {
        "success": True,
        "message": "Merged Helpdesk Domain & HR Attendance API is running",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "employees": "/api/employees",
            "helpdesk_teams": "/api/helpdesk/teams",
            "projects": "/api/helpdesk/projects",
            "tasks": "/api/helpdesk/tasks",
            "domain_rules": "/api/helpdesk/domain-rules",
            "tickets": "/api/helpdesk/tickets",
            "attendance": "/api/attendance",
            "leaves": "/api/leaves",
        },
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check with database status."""
    try:
        db = Database.get_db()
        await db.command("ping")
        db_status = "connected"
    except Exception:
        db_status = "disconnected"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status,
        "version": "1.0.0",
    }
