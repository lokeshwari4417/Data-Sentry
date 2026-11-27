"""
Explainable Privacy Risk Scoring Engine
Calculates document privacy risk score (0-100) based on entity count,
severity weights, confidence levels, category diversity, and repeated exposure damping.
"""
from typing import List, Dict, Any, Tuple
import math

# Severity Weightings
SEVERITY_WEIGHTS = {
    "CRITICAL": 25.0, # Passwords, Private Keys, Full Card, Aadhaar, Bank Acc
    "HIGH": 15.0,     # PAN, Passport, DOB, Medical MRN, DL
    "MEDIUM": 7.0,    # Email, Phone, IFSC, UPI, Name, Emp ID
    "LOW": 3.0        # General demographic, timestamps, minor identifiers
}

CATEGORY_MULTIPLIERS = {
    "Confidential": 1.4,
    "Financial": 1.3,
    "Personal": 1.1,
    "Other": 1.0
}

def calculate_privacy_risk_score(entities: List[Dict[str, Any]]) -> Tuple[float, str, Dict[str, Any]]:
    """
    Computes an explainable normalized score from 0.0 to 100.0.
    Returns (score, level, breakdown_dict).
    Score ranges:
      0 - 29: LOW
      30 - 59: MEDIUM
      60 - 79: HIGH
      80 - 100: CRITICAL
    """
    if not entities:
        return 0.0, "LOW", {
            "base_score": 0.0,
            "category_diversity_factor": 1.0,
            "repeated_exposure_damping": 1.0,
            "critical_credentials_present": False,
            "explanation": "No sensitive entities detected in this document."
        }

    raw_weighted_sum = 0.0
    entity_counts_by_type: Dict[str, int] = {}
    categories_present = set()
    has_critical_credential = False
    severities_count = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}

    for entity in entities:
        etype = entity.get("entity_type", "UNKNOWN")
        category = entity.get("category", "Other")
        severity = entity.get("severity", "MEDIUM")
        confidence = float(entity.get("confidence", 0.8))
        
        categories_present.add(category)
        severities_count[severity] = severities_count.get(severity, 0) + 1

        # Check for critical secrets/credentials
        if category == "Confidential" and severity == "CRITICAL":
            has_critical_credential = True

        # Repeated exposure damping: consecutive occurrences of same entity add diminishing weight
        count = entity_counts_by_type.get(etype, 0)
        entity_counts_by_type[etype] = count + 1
        damping = 1.0 / math.sqrt(count + 1)

        weight = SEVERITY_WEIGHTS.get(severity, 7.0)
        multiplier = CATEGORY_MULTIPLIERS.get(category, 1.0)

        raw_weighted_sum += weight * multiplier * confidence * damping

    # Category diversity bonus (documents leaking across multiple distinct domains carry elevated exposure)
    diversity_factor = 1.0 + (0.1 * (len(categories_present) - 1))
    
    # Credential exposure penalty
    credential_boost = 15.0 if has_critical_credential else 0.0

    # Non-linear asymptotic mapping to bound strictly between 0 and 100
    # Formula: 100 * (1 - exp(-k * x))
    k = 0.022
    mapped_score = 100.0 * (1.0 - math.exp(-k * raw_weighted_sum * diversity_factor))
    final_score = min(100.0, max(0.0, mapped_score + credential_boost))
    final_score = round(final_score, 1)

    # Classify Risk Level
    if final_score >= 80.0:
        risk_level = "CRITICAL"
    elif final_score >= 60.0:
        risk_level = "HIGH"
    elif final_score >= 30.0:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    breakdown = {
        "raw_weighted_sum": round(raw_weighted_sum, 2),
        "diversity_factor": round(diversity_factor, 2),
        "categories_found": list(categories_present),
        "severities_count": severities_count,
        "critical_credentials_present": has_critical_credential,
        "explanation": f"Document contains {len(entities)} sensitive entities across {len(categories_present)} category/categories with {severities_count['CRITICAL']} critical-risk items."
    }

    return final_score, risk_level, breakdown
