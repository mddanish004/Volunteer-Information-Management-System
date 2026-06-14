from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import admin, analytics, attendance, auth, events, volunteers

app = FastAPI(
    title="NayePankh VIMS",
    description=(
        "Volunteer Information Management System for NayePankh Foundation.\n\n"
        "## Features\n"
        "- Role-based registration and login (`ADMIN`, `VOLUNTEER`)\n"
        "- Volunteer profile management\n"
        "- Event creation and registration\n"
        "- Attendance tracking\n"
        "- Admin dashboard and analytics\n\n"
        "## Authentication\n"
        "Register or login to receive a JWT token. "
        "Use `Authorization: Bearer <token>` for protected routes."
    ),
    version="1.0.0",
    contact={
        "name": "NayePankh Foundation",
    },
    license_info={
        "name": "Educational Use",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"
app.include_router(auth.router, prefix=api_prefix)
app.include_router(volunteers.router, prefix=api_prefix)
app.include_router(events.router, prefix=api_prefix)
app.include_router(attendance.router, prefix=api_prefix)
app.include_router(admin.router, prefix=api_prefix)
app.include_router(analytics.router, prefix=api_prefix)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "errors": [],
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = []
    for error in exc.errors():
        errors.append(
            {
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
            }
        )
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation failed",
            "errors": errors,
        },
    )


@app.get("/", tags=["health"])
def root():
    return {
        "success": True,
        "message": "Welcome to NayePankh VIMS API",
        "data": {
            "docs": "/docs",
            "version": "1.0.0",
        },
    }
