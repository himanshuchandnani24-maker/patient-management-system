# Patient Registration and Management System

A lightweight REST API built with **Python**, **FastAPI**, and **SQLite** for registering, listing, and searching patients.

## Features

- **Register a Patient (`POST /patients`)**
  - Validates mandatory fields (`name`, `age`, `gender`, `mobile_number`, `blood_group`).
  - Automatically generates a unique `patient_id` in the format `PAT-XXXXXXXX` (`uuid.uuid4().hex[:8].upper()`).
  - Enforces:
    - Non-empty mandatory fields
    - `age` as an integer between `0` and `120` (rejects decimals and out-of-range values)
    - `mobile_number` with exactly 10 digits
    - `blood_group` restricted to `A+`, `A-`, `B+`, `B-`, `AB+`, `AB-`, `O+`, `O-`
- **List All Patients (`GET /patients`)**
  - Retrieves all registered patients from SQLite.
- **Search Patient by ID (`GET /patients/{patient_id}`)**
  - Fetches a patient by their unique `patient_id` or returns `404 Not Found`.
- **Interactive Swagger Documentation**
  - Available at `/docs`.

## Project Structure

```text
patient-management-system/
├── main.py           # FastAPI application, routes, and validation error handler
├── database.py       # SQLite connection and CRUD helper functions
├── models.py         # Pydantic request/response schemas and validators
├── test_main.py      # Pytest suite using TestClient and a temporary SQLite DB
├── requirements.txt  # Python dependencies
└── README.md         # Project documentation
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

```bash
pip install -r requirements.txt
```

### 3. Run the API Server

```bash
uvicorn main:app --reload
```

Once running, open the Swagger UI in your browser:
- **Swagger UI:** http://127.0.0.1:8000/docs

## Sample API Requests (Dummy Data)

### Register a Patient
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

### Get All Patients
```bash
curl "http://127.0.0.1:8000/patients"
```

### Search Patient by ID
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
- **AI Coding Assistant (Antigravity / Gemini)** for structuring, code generation, and test drafting.
