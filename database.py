import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "patients.db")


@contextmanager
def get_connection(db_path: Optional[str] = None) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection that commits on success and always closes."""
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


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
    """Search for a single patient by their unique patient_id (case-insensitive)."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT patient_id, name, age, gender, mobile_number, blood_group
            FROM patients
            WHERE UPPER(patient_id) = UPPER(?)
            """,
            (patient_id.strip(),),
        ).fetchone()
    return dict(row) if row else None
