import re

import pytest
from fastapi.testclient import TestClient

import database
from main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    test_db = tmp_path / "test_patients.db"
    monkeypatch.setattr(database, "DB_PATH", str(test_db))
    with TestClient(app) as test_client:
        yield test_client


def test_register_patient_success(client):
    payload = {
        "name": "Aarav Sharma",
        "age": 28,
        "gender": "Male",
        "mobile_number": "9876543210",
        "blood_group": "O+",
    }
    response = client.post("/patients", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert re.match(r"^PAT-[A-F0-9]{8}$", data["patient_id"])
    assert data["name"] == "Aarav Sharma"
    assert data["age"] == 28
    assert data["gender"] == "Male"
    assert data["mobile_number"] == "9876543210"
    assert data["blood_group"] == "O+"


def test_get_all_patients(client):
    patients = [
        {
            "name": "Priya Nair",
            "age": 34,
            "gender": "Female",
            "mobile_number": "9123456789",
            "blood_group": "A+",
        },
        {
            "name": "Rohan Verma",
            "age": 45,
            "gender": "Male",
            "mobile_number": "9988776655",
            "blood_group": "AB-",
        },
    ]
    for p in patients:
        res = client.post("/patients", json=p)
        assert res.status_code == 201

    response = client.get("/patients")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert {item["name"] for item in data} == {"Priya Nair", "Rohan Verma"}


def test_get_patient_by_id_found(client):
    created = client.post(
        "/patients",
        json={
            "name": "Sneha Iyer",
            "age": 22,
            "gender": "Female",
            "mobile_number": "9012345678",
            "blood_group": "B+",
        },
    ).json()

    response = client.get(f"/patients/{created['patient_id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_patient_by_id_not_found(client):
    response = client.get("/patients/PAT-00000000")
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient with ID 'PAT-00000000' not found"


@pytest.mark.parametrize(
    "bad_payload",
    [
        # Empty / whitespace-only mandatory fields
        {
            "name": "   ",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 30,
            "gender": "",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        # Invalid ages (negative, >120, decimal, boolean)
        {
            "name": "Test User",
            "age": -1,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 121,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 25.5,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": True,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        # Invalid mobile numbers (less than 10 digits, more than 10, letters)
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "12345",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "98765432101",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "98765abc10",
            "blood_group": "O+",
        },
        # Invalid blood group
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "XYZ",
        },
    ],
)
def test_register_patient_invalid_inputs(client, bad_payload):
    response = client.post("/patients", json=bad_payload)
    assert response.status_code == 422
    assert response.json()["detail"] == "Validation failed"
