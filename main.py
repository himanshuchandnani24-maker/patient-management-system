import sqlite3
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import database
from models import (
    ErrorResponse,
    PatientCreate,
    PatientResponse,
    ValidationErrorResponse,
)

MAX_ID_RETRIES = 3


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize the SQLite database when the application starts."""
    database.init_db()
    yield


app = FastAPI(
    title="Patient Registration and Management System",
    description="REST API for registering, listing, and searching patients.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return clean, readable error messages for invalid payloads or malformed JSON."""
    errors = []
    for err in exc.errors():
        if err.get("type") == "json_invalid":
            errors.append(
                {"field": "body", "message": "Malformed JSON in request body"}
            )
        else:
            field = ".".join(str(loc) for loc in err["loc"] if loc != "body")
            errors.append({"field": field or "body", "message": err["msg"]})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": "Validation failed", "errors": errors},
    )


@app.post(
    "/patients",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new patient",
    responses={
        422: {"model": ValidationErrorResponse, "description": "Validation Error"},
        503: {"model": ErrorResponse, "description": "Service Unavailable"},
    },
)
def register_patient(payload: PatientCreate) -> dict:
    """Validate patient details, generate a unique patient ID, and save to SQLite."""
    for _ in range(MAX_ID_RETRIES):
        patient_id = f"PAT-{uuid.uuid4().hex[:8].upper()}"
        patient_record = {
            "patient_id": patient_id,
            "name": payload.name,
            "age": payload.age,
            "gender": payload.gender,
            "mobile_number": payload.mobile_number,
            "blood_group": payload.blood_group,
        }
        try:
            return database.insert_patient(patient_record)
        except sqlite3.IntegrityError:
            continue

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Could not generate a unique patient ID. Please try again.",
    )


@app.get(
    "/patients",
    response_model=list[PatientResponse],
    status_code=status.HTTP_200_OK,
    summary="Retrieve all registered patients",
)
def list_patients() -> list[dict]:
    """Return a list of all registered patients."""
    return database.get_all_patients()


@app.get(
    "/patients/{patient_id}",
    response_model=PatientResponse,
    status_code=status.HTTP_200_OK,
    summary="Search for a patient by ID",
    responses={
        404: {"model": ErrorResponse, "description": "Patient not found"},
        422: {"model": ValidationErrorResponse, "description": "Validation Error"},
    },
)
def get_patient(patient_id: str) -> dict:
    """Retrieve a single patient using their unique patient ID."""
    patient = database.get_patient_by_id(patient_id)
    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with ID '{patient_id}' not found",
        )
    return patient
