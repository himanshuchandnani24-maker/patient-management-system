from pydantic import BaseModel, StrictInt, field_validator

VALID_BLOOD_GROUPS = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}


class PatientCreate(BaseModel):
    """Schema for validating incoming patient registration requests."""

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

    @field_validator("age")
    @classmethod
    def check_valid_age(cls, value: int) -> int:
        """Ensure age is a valid integer between 0 and 120."""
        if value < 0 or value > 120:
            raise ValueError("Age must be an integer between 0 and 120")
        return value

    @field_validator("mobile_number")
    @classmethod
    def check_mobile_number(cls, value: str) -> str:
        """Ensure mobile number contains exactly 10 digits."""
        if not (value.isdigit() and len(value) == 10):
            raise ValueError("Mobile number must contain exactly 10 digits")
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
