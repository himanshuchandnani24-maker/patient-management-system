import re
import unicodedata

from pydantic import BaseModel, ConfigDict, StrictInt, field_validator

VALID_BLOOD_GROUPS = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
VALID_GENDERS = {"male": "Male", "female": "Female", "other": "Other"}


class PatientCreate(BaseModel):
    """Schema for validating incoming patient registration requests."""

    model_config = ConfigDict(extra="forbid")

    name: str
    age: StrictInt
    gender: str
    mobile_number: str
    blood_group: str

    @field_validator("name", "gender", "mobile_number", "blood_group")
    @classmethod
    def check_not_empty(cls, value: str) -> str:
        """Ensure mandatory text fields are not empty or whitespace-only."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned

    @field_validator("name")
    @classmethod
    def check_valid_name(cls, value: str) -> str:
        """Allow letters from any language, spaces and name punctuation."""
        if len(value) < 2 or len(value) > 100:
            raise ValueError("Name must be between 2 and 100 characters")
        allowed = all(
            ch.isalpha() or unicodedata.category(ch).startswith("M") or ch in " .'-’"
            for ch in value
        )
        if not allowed or not any(ch.isalpha() for ch in value):
            raise ValueError(
                "Name may only contain letters, spaces, periods, hyphens, and apostrophes"
            )
        return value

    @field_validator("age")
    @classmethod
    def check_valid_age(cls, value: int) -> int:
        """Ensure age is a valid integer between 0 and 120."""
        if value < 0 or value > 120:
            raise ValueError("Age must be an integer between 0 and 120")
        return value

    @field_validator("gender")
    @classmethod
    def check_valid_gender(cls, value: str) -> str:
        """Ensure gender is Male, Female, or Other (case-insensitive)."""
        normalized = VALID_GENDERS.get(value.lower())
        if normalized is None:
            raise ValueError("Gender must be one of: Male, Female, Other")
        return normalized

    @field_validator("mobile_number")
    @classmethod
    def check_mobile_number(cls, value: str) -> str:
        """Ensure mobile number has exactly 10 ASCII digits and is not all zeros."""
        if not re.fullmatch(r"[0-9]{10}", value):
            raise ValueError("Mobile number must contain exactly 10 ASCII digits (0-9)")
        if value == "0000000000":
            raise ValueError("Mobile number cannot be all zeros")
        return value

    @field_validator("blood_group")
    @classmethod
    def check_blood_group(cls, value: str) -> str:
        """Ensure blood group is one of the 8 standard ABO/Rh types."""
        normalized = value.upper()
        if normalized not in VALID_BLOOD_GROUPS:
            raise ValueError(
                "Blood group must be one of: A+, A-, B+, B-, AB+, AB-, O+, O-"
            )
        return normalized


class PatientResponse(BaseModel):
    """Schema for returning patient details in API responses."""

    patient_id: str
    name: str
    age: int
    gender: str
    mobile_number: str
    blood_group: str


class ValidationErrorItem(BaseModel):
    """Schema for a single field validation error."""

    field: str
    message: str


class ValidationErrorResponse(BaseModel):
    """Schema for 422 validation error responses in Swagger docs."""

    detail: str
    errors: list[ValidationErrorItem]


class ErrorResponse(BaseModel):
    """Schema for standard error responses (e.g., 404, 503) in Swagger docs."""

    detail: str
