import re
import uuid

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
        "gender": "male",
        "mobile_number": "9876543210",
        "blood_group": "o+",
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


@pytest.mark.parametrize("unicode_name", ["आरव शर्मा", "José"])
def test_register_patient_unicode_names(client, unicode_name):
    payload = {
        "name": unicode_name,
        "age": 30,
        "gender": "Male",
        "mobile_number": "9876543210",
        "blood_group": "A+",
    }
    response = client.post("/patients", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == unicode_name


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


def test_get_patient_by_id_found_and_case_insensitive(client):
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

    # Exact match
    response = client.get(f"/patients/{created['patient_id']}")
    assert response.status_code == 200
    assert response.json() == created

    # Case-insensitive match
    lower_response = client.get(f"/patients/{created['patient_id'].lower()}")
    assert lower_response.status_code == 200
    assert lower_response.json() == created


def test_get_patient_by_id_not_found(client):
    response = client.get("/patients/PAT-00000000")
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient with ID 'PAT-00000000' not found"


def test_duplicate_patient_id_handled_gracefully(client, monkeypatch):
    fixed_uuid = uuid.UUID("12345678-1234-5678-1234-567812345678")
    monkeypatch.setattr(uuid, "uuid4", lambda: fixed_uuid)

    payload = {
        "name": "Aarav Sharma",
        "age": 28,
        "gender": "Male",
        "mobile_number": "9876543210",
        "blood_group": "O+",
    }
    first = client.post("/patients", json=payload)
    assert first.status_code == 201

    second = client.post("/patients", json=payload)
    assert second.status_code == 503
    assert "unique patient ID" in second.json()["detail"]


def test_malformed_json_error_identifies_body(client):
    response = client.post(
        "/patients",
        content='{"name": "Aarav", ',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    body = response.json()
    assert body["detail"] == "Validation failed"
    assert body["errors"] == [
        {"field": "body", "message": "Malformed JSON in request body"}
    ]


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
        # Invalid names (numbers-only, too short, too long, control chars, symbols)
        {
            "name": "123456",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "A\u0000B",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "a@#$",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "A",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        {
            "name": "A" * 101,
            "age": 30,
            "gender": "Male",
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
        # Invalid gender
        {
            "name": "Test User",
            "age": 30,
            "gender": "Unknown",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        # Invalid mobile numbers (length, letters, non-English digits, superscripts, all zeros)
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
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "١٢٣٤٥٦٧٨٩٠",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "987654321²",
            "blood_group": "O+",
        },
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "0000000000",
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
        # Missing mandatory field
        {
            "name": "Test User",
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
        },
        # Unexpected extra field
        {
            "name": "Test User",
            "age": 30,
            "gender": "Male",
            "mobile_number": "9876543210",
            "blood_group": "O+",
            "extra_field": "not_allowed",
        },
    ],
)
def test_register_patient_invalid_inputs(client, bad_payload):
    response = client.post("/patients", json=bad_payload)
    assert response.status_code == 422
    assert response.json()["detail"] == "Validation failed"
