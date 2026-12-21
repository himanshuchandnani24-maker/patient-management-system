import sqlite3
from typing import Optional

DB_PATH = "patients.db"


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Create and return a SQLite database connection with row factory enabled."""
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    """Initialize the patients table if it does not already exist."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS patients (
                patient_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                mobile_number TEXT NOT NULL,
                blood_group TEXT NOT NULL
            )
            """
        )
        conn.commit()


def insert_patient(patient: dict, db_path: Optional[str] = None) -> dict:
    """Insert a new patient record into the database and return it."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO patients (patient_id, name, age, gender, mobile_number, blood_group)
            VALUES (:patient_id, :name, :age, :gender, :mobile_number, :blood_group)
            """,
            patient,
        )
        conn.commit()
    return patient


def get_all_patients(db_path: Optional[str] = None) -> list[dict]:
    """Retrieve all registered patients from the database."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT patient_id, name, age, gender, mobile_number, blood_group
            FROM patients
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_patient_by_id(patient_id: str, db_path: Optional[str] = None) -> Optional[dict]:
    """Search for a single patient by their unique patient_id."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT patient_id, name, age, gender, mobile_number, blood_group
            FROM patients
            WHERE patient_id = ?
            """,
            (patient_id,),
        ).fetchone()
    return dict(row) if row else None
