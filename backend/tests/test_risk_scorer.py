import pytest
from app.ai.risk_scorer import calculate_privacy_risk_score

def test_risk_scoring_bounds():
    # Empty detections should be zero risk
    score, level, breakdown = calculate_privacy_risk_score([])
    assert score == 0.0
    assert level == "LOW"

    # Single phone number detection
    phone_entity = [{
        "entity_type": "PHONE_NUMBER",
        "category": "Personal",
        "severity": "MEDIUM",
        "confidence": 0.9
    }]
    score1, level1, _ = calculate_privacy_risk_score(phone_entity)
    assert 0.0 < score1 < 40.0

    # Critical secret key and bank account should be high/critical risk
    critical_entities = [
        {"entity_type": "PLAINTEXT_PASSWORD", "category": "Confidential", "severity": "CRITICAL", "confidence": 0.95},
        {"entity_type": "BANK_ACCOUNT_NUMBER", "category": "Financial", "severity": "CRITICAL", "confidence": 0.90},
        {"entity_type": "AADHAAR_NUMBER", "category": "Personal", "severity": "CRITICAL", "confidence": 0.95},
        {"entity_type": "PAN_NUMBER", "category": "Financial", "severity": "HIGH", "confidence": 0.90},
    ]
    score2, level2, breakdown2 = calculate_privacy_risk_score(critical_entities)
    assert score2 >= 60.0
    assert score2 <= 100.0
    assert level2 in ["HIGH", "CRITICAL"]
    assert breakdown2["critical_credentials_present"] == True
