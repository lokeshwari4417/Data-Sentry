import pytest
from app.ai.recognizers.indian_entities import (
    validate_verhoeff,
    detect_indian_entities,
    PAN_REGEX,
    IFSC_REGEX,
    UPI_REGEX
)

def test_verhoeff_algorithm():
    # Valid Aadhaar numbers generated via Verhoeff checksum calculation
    # e.g., 2183 9201 4758
    assert validate_verhoeff("218392014758") == True
    # Mutating single digit must invalidate checksum
    assert validate_verhoeff("218392014759") == False
    assert validate_verhoeff("123456789012") == False
    assert validate_verhoeff("invalid") == False

def test_pan_regex():
    valid_pan = "ABCDE1234F"
    match = PAN_REGEX.search(valid_pan)
    assert match is not None
    assert match.group(1).upper() == valid_pan

    # Invalid PAN format
    invalid_pan = "12345ABCDE"
    assert PAN_REGEX.search(invalid_pan) is None

def test_ifsc_regex():
    valid_ifsc = "SBIN0001234"
    match = IFSC_REGEX.search(valid_ifsc)
    assert match is not None
    assert match.group(1).upper() == valid_ifsc

    invalid_ifsc = "SBIN1001234" # 5th char must be 0
    assert IFSC_REGEX.search(invalid_ifsc) is None

def test_upi_regex():
    sample_upi = "merchant@okhdfcbank"
    match = UPI_REGEX.search(sample_upi)
    assert match is not None
    assert match.group(1) == sample_upi

def test_detect_indian_entities():
    sample_text = """
    Customer Profile:
    Name: Test Customer
    Aadhaar Number: 2183 9201 4758
    PAN Card: ABCDE1234F
    Contact Phone: 9876543210
    Bank IFSC: HDFC0000123
    UPI ID: customer@okhdfcbank
    """
    findings = detect_indian_entities(sample_text, page_number=1)
    types_found = [f["entity_type"] for f in findings]

    assert "AADHAAR_NUMBER" in types_found
    assert "PAN_NUMBER" in types_found
    assert "PHONE_NUMBER" in types_found
    assert "IFSC_CODE" in types_found
    assert "UPI_ID" in types_found
