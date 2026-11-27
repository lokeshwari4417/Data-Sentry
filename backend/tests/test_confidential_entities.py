import pytest
from app.ai.recognizers.confidential_entities import detect_confidential_entities

def test_detect_confidential_entities():
    sample_text = """
    Config settings:
    AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
    OPENAI_API_KEY=sk-test1234567890abcdefghijklmnop
    api_key: "secret_api_key_998877665544"
    db_password: "SuperSecretPassword123!"
    jwt_token = eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozS6-testsignature12345
    """
    findings = detect_confidential_entities(sample_text, page_number=1)
    types_found = [f["entity_type"] for f in findings]

    assert "AWS_ACCESS_KEY" in types_found
    assert "SECRET_KEY_CREDENTIAL" in types_found
    assert "PLAINTEXT_PASSWORD" in types_found
    assert "JWT_TOKEN" in types_found
