import pytest
from app.ai.recognizers.financial_entities import validate_luhn, detect_financial_entities

def test_luhn_algorithm():
    # Valid Visa card test number (synthetic test fixture)
    assert validate_luhn("4532015112830366") == True
    # Mutating last check digit should fail
    assert validate_luhn("4532015112830367") == False

def test_detect_financial_entities():
    sample_text = """
    Payment Details:
    Card Number: 4532-0151-1283-0366
    CVV: 789
    Beneficiary Account Number: 102938475612
    """
    findings = detect_financial_entities(sample_text, page_number=1)
    types_found = [f["entity_type"] for f in findings]

    assert "CREDIT_DEBIT_CARD" in types_found
    assert "CARD_CVV" in types_found
    assert "BANK_ACCOUNT_NUMBER" in types_found
