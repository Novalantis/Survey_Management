"""Custom Pydantic validators if needed."""

import re

def validate_phone(phone: str) -> str:
    # Basic cleanup
    clean = re.sub(r"[^\d+]", "", phone)
    if len(clean) < 5 or len(clean) > 20:
        raise ValueError("Invalid phone number length")
    return clean
