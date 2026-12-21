# Patient Registration and Management System

A lightweight REST API built with **Python**, **FastAPI**, and **SQLite** for registering, listing, and searching patients.

## Requirements

- **Python 3.10+** (tested on **Python 3.13.1**)

## Features

- **Register a Patient (`POST /patients`)**
  - Validates mandatory fields (`name`, `age`, `gender`, `mobile_number`, `blood_group`) and rejects unexpected extra fields.
  - Automatically generates a unique `patient_id` in the format `PAT-XXXXXXXX` (`uuid.uuid4().hex[:8].upper()`), with duplicate-ID collision handling.
  - Enforces:
    - Non-empty mandatory fields
    - `name`: 2–100 characters and must contain alphabetic characters (rejects numbers-only names)
    - `age`: integer between `0` and `120` (rejects decimals, booleans, and out-of-range values)
    - `gender`: restricted to `Male`, `Female`, or `Other` (case-insensitive)
    - `mobile_number`: exactly 10 ASCII digits (`0-9`) and cannot be `0000000000`
    - `blood_group`: restricted to `A+`, `A-`, `B+`, `B-`, `AB+`, `AB-`, `O+`, `O-`
- **List All Patients (`GET /patients`)**
  - Retrieves all registered patients from SQLite.
- **Search Patient by ID (`GET /patients/{patient_id}`)**
  - Case-insensitive lookup by `patient_id`; returns `404 Not Found` if not present.
- **Interactive Swagger Documentation**
  - Available at `/docs`, including documented `422` validation and `404` error schemas.

## Project Structure

```text
patient-management-system/
├── main.py              # FastAPI application, routes, and validation error handler
├── database.py          # SQLite connection manager and CRUD helper functions
├── models.py            # Pydantic request/response/error schemas and validators
├── test_main.py         # Pytest suite using TestClient and a temporary SQLite DB
├── requirements.txt     # Pinned runtime dependencies
├── requirements-dev.txt # Pinned development and testing dependencies
├── .gitignore           # Excludes venv, cache files, and local SQLite DB
└── README.md            # Project documentation
```

## Setup & Execution

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

For running the API only:
```bash
pip install -r requirements.txt
```

For development and running tests:
```bash
pip install -r requirements-dev.txt
```

### 3. Run the API Server

```bash
uvicorn main:app --reload
```

Once running, open the Swagger UI in your browser:
- **Swagger UI:** http://127.0.0.1:8000/docs

## Sample API Requests (Dummy Data)

### Windows PowerShell (`Invoke-RestMethod`)

**Register a Patient:**
```powershell
$body = @{
    name          = "Aarav Sharma"
    age           = 28
    gender        = "Male"
    mobile_number = "9876543210"
    blood_group   = "O+"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/patients" -Method Post -ContentType "application/json" -Body $body
```

**Get All Patients:**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/patients" -Method Get
```

**Search Patient by ID:**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/patients/PAT-A1B2C3D4" -Method Get
```

### macOS / Linux / Git Bash (`curl`)

**Register a Patient:**
```bash
curl -X POST "http://127.0.0.1:8000/patients" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Aarav Sharma",
    "age": 28,
    "gender": "Male",
    "mobile_number": "9876543210",
    "blood_group": "O+"
  }'
```

**Get All Patients:**
```bash
curl "http://127.0.0.1:8000/patients"
```

**Search Patient by ID:**
```bash
curl "http://127.0.0.1:8000/patients/PAT-A1B2C3D4"
```

## Running Automated Tests

Tests use `pytest`, FastAPI `TestClient` (`httpx`), and an isolated temporary SQLite database:

```bash
pytest -v
```

## External Resources & AI Tools Used

- **FastAPI & Pydantic Documentation** for schema validation and OpenAPI/Swagger integration.
- **AI Coding Assistant (claude/chatgpt/Gemini/copliot)** for structuring, code generation, and test drafting.
