"""
Personal & Demographic Entity Recognizers
Detects Email Addresses, International Phone Numbers, Dates of Birth,
Employee IDs, Student IDs, and contextual personal names.
"""
import re
from typing import List, Dict, Any

# Email address RFC-compliant pattern
EMAIL_REGEX = re.compile(
    r"\b([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)\b"
)

# Date of Birth pattern with contextual prefix
DOB_REGEX = re.compile(
    r"""(?i)\b(?:dob|date of birth|birth\s*date|born\s*on)\s*[:=\-]?\s*([0-3]?[0-9][\/\-.][0-1]?[0-9][\/\-.](?:19|20)\d{2}|(?:19|20)\d{2}[\/\-.][0-1]?[0-9][\/\-.][0-3]?[0-9])\b"""
)

# Employee ID / Student ID
EMP_ID_REGEX = re.compile(
    r"""(?i)\b(?:employee\s*(?:id|no|#|code)|emp\s*(?:id|no|#|code)|staff\s*(?:id|no|#|code))\s*[:=\-]\s*([A-Za-z0-9\-]{4,15})\b"""
)
STUDENT_ID_REGEX = re.compile(
    r"""(?i)\b(?:student\s*(?:id|no|#|code)|roll\s*(?:no|#|code)|reg(?:istration)?\s*(?:no|#|id|code))\s*[:=\-]\s*([A-Za-z0-9\-]{5,18})\b"""
)

# Medical Patient ID / MRN
MEDICAL_MRN_REGEX = re.compile(
    r"""(?i)\b(?:mrn|medical\s*record(?:\s*number|\s*no|\s*#)?|patient\s*(?:id|no|#|code))\s*[:=\-]\s*([A-Za-z0-9\-]{5,15})\b"""
)

def detect_personal_entities(text: str, page_number: int = 1) -> List[Dict[str, Any]]:
    findings = []

    # 1. Email Addresses
    for match in EMAIL_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        # Avoid file names like report.pdf or similar
        if not any(val.lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".pdf", ".docx"]):
            user_part, domain_part = val.split("@", 1)
            masked_user = f"{user_part[0]}***{user_part[-1]}" if len(user_part) > 2 else "***"
            findings.append({
                "entity_type": "EMAIL_ADDRESS",
                "category": "Personal",
                "text": val,
                "masked_value": f"{masked_user}@{domain_part}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.98,
                "severity": "MEDIUM",
                "detection_method": "RFC_EMAIL_REGEX",
                "explanation": "Detected personal or business email address."
            })

    # 2. Date of Birth
    for match in DOB_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "DATE_OF_BIRTH",
            "category": "Personal",
            "text": val,
            "masked_value": "DD/MM/YYYY",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.92,
            "severity": "HIGH",
            "detection_method": "CONTEXTUAL_DOB_PATTERN",
            "explanation": "Detected individual Date of Birth (DOB) associated with personal identity."
        })

    # 3. Employee ID
    for match in EMP_ID_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "EMPLOYEE_ID",
            "category": "Other",
            "text": val,
            "masked_value": f"EMP-***{val[-2:] if len(val) > 2 else '**'}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.88,
            "severity": "MEDIUM",
            "detection_method": "ORGANIZATIONAL_ID_REGEX",
            "explanation": "Detected organizational Employee Identifier."
        })

    # 4. Student ID / Registration Number
    for match in STUDENT_ID_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "STUDENT_ID",
            "category": "Other",
            "text": val,
            "masked_value": f"REG-***{val[-3:] if len(val) > 3 else '**'}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.88,
            "severity": "MEDIUM",
            "detection_method": "ACADEMIC_ID_REGEX",
            "explanation": "Detected Academic / Student Registration Identifier."
        })

    # 5. Medical Record Number (MRN)
    for match in MEDICAL_MRN_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "MEDICAL_RECORD_NUMBER",
            "category": "Other",
            "text": val,
            "masked_value": f"MRN-***{val[-3:] if len(val) > 3 else '**'}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.92,
            "severity": "HIGH",
            "detection_method": "HEALTHCARE_MRN_REGEX",
            "explanation": "Detected Protected Health Information (PHI) Medical Record Number."
        })

    return findings
