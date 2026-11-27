"""
Indian Sensitive Entity Recognizers
Implements deterministic regex, checksum algorithms (Verhoeff for Aadhaar),
contextual validation, and format validation for Indian personal & financial identifiers:
- Aadhaar (standard 12-digit & masked format)
- PAN (Permanent Account Number with 4th character status validation)
- Indian Mobile (+91, 0, 10-digit with negative digit boundary checks)
- IFSC Code (Bank prefix validation & routing structure)
- UPI Virtual Payment Handles (Extended fintech provider list)
- Indian Passport (Contextual travel document validation)
- Indian Driving Licence (State/UT code validation)
- Indian Voter ID / EPIC (Contextual electoral card validation)
- Indian Vehicle Registration Certificate (RC)
- Indian GSTIN (Goods and Services Tax Identification Number)
"""
import re
from typing import List, Dict, Any, Optional

# --- Verhoeff Algorithm for Aadhaar Validation ---
_VERHOEFF_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
]

_VERHOEFF_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]
]

_VERHOEFF_INV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]

def validate_verhoeff(num_str: str) -> bool:
    """Validates a numeric string against the Verhoeff checksum algorithm."""
    clean = re.sub(r"\D", "", num_str)
    if not clean or len(clean) != 12:
        return False
    # Reject dummy numbers with all identical digits (e.g. 222222222222)
    if len(set(clean)) == 1:
        return False
    c = 0
    for i, item in enumerate(reversed(clean)):
        c = _VERHOEFF_D[c][_VERHOEFF_P[i % 8][int(item)]]
    return c == 0

# Official 2-letter State & Union Territory Codes in India
INDIAN_STATE_CODES = {
    "AN", "AP", "AR", "AS", "BR", "CG", "CH", "DD", "DL", "DN",
    "GA", "GJ", "HP", "HR", "JH", "JK", "KA", "KL", "LA", "LD",
    "MH", "ML", "MN", "MP", "MZ", "NL", "OD", "PB", "PY", "RJ",
    "SK", "TN", "TR", "TS", "UK", "UP", "WB"
}

# Major RBI Bank IFSC 4-letter prefixes
KNOWN_BANK_PREFIXES = {
    "SBIN", "HDFC", "ICIC", "PUNB", "BARB", "KKBK", "UTIB", "IOBA", "UBIN", "CNRB",
    "INDB", "YESB", "IDFB", "FDRL", "MAHB", "BKID", "CBIN", "PSIB", "JAKA", "KVBL",
    "SIBL", "CSBK", "DCBL", "RBLN", "TMBL", "BDBL", "IBKL", "KARB", "AUCB", "ESFB"
}

# Recognized 4th character status codes in Indian PAN
VALID_PAN_4TH_CHARS = {"P", "C", "H", "A", "B", "G", "J", "L", "F", "T"}
PAN_STATUS_DESC = {
    "P": "Individual",
    "C": "Company",
    "H": "Hindu Undivided Family (HUF)",
    "A": "Association of Persons (AOP)",
    "B": "Body of Individuals (BOI)",
    "G": "Government Agency",
    "J": "Artificial Juridical Person",
    "L": "Local Authority",
    "F": "Firm / LLP",
    "T": "Trust"
}

# --- Regular Expressions for Indian Identifiers ---
# Aadhaar standard: 12 digits, does not begin with 0 or 1, optional spaces/hyphens
AADHAAR_REGEX = re.compile(r"(?<!\d)([2-9]\d{3}[\s\-]?\d{4}[\s\-]?\d{4})(?!\d)")

# Masked Aadhaar: 8 masked chars followed by 4 digits (e.g., XXXX-XXXX-1234 or ********1234)
MASKED_AADHAAR_REGEX = re.compile(
    r"(?<![A-Za-z0-9])((?:[Xx\*]{4}[\s\-]?[Xx\*]{4}[\s\-]?|[Xx\*]{8}[\s\-]?)\d{4})(?!\d)"
)

# PAN: 5 uppercase letters, 4 digits, 1 uppercase letter
PAN_REGEX = re.compile(r"(?<![A-Za-z0-9])([A-Z]{5}\d{4}[A-Z])(?![A-Za-z0-9])", re.IGNORECASE)

# Indian Mobile: strict boundaries, optional +91, 91, or 0, followed by 10 digits starting with 6, 7, 8, 9
INDIAN_MOBILE_REGEX = re.compile(
    r"(?<!\d)(?:(?:\+91[\s\-]?)?(?:91[\s\-]?)?(?:0[\s\-]?)?([6-9]\d{4}[\s\-]?\d{5}))(?!\d)"
)

# IFSC Code: 4 uppercase letters, 0, followed by 6 alphanumeric characters
IFSC_REGEX = re.compile(r"(?<![A-Za-z0-9])([A-Z]{4}0[A-Z0-9]{6})(?![A-Za-z0-9])", re.IGNORECASE)

# UPI Virtual Payment Address (VPA)
UPI_REGEX = re.compile(
    r"(?<![A-Za-z0-9])([a-zA-Z0-9.\-_]{2,49}@(okhdfcbank|okaxis|oksbi|okicici|paytm|ybl|ibl|axl|upi|sbi|hdfcbank|icici|barodampay|pnb|allbank|federal|kotak|apl|abfspay|idfcbank|aubank|indus|postbank|jupiteraxis|slice|superyes|fkaxis|naviaxis|yesbank|cred|airtel|fampay|freecharge|gpay|phonepe))\b(?!\.(?:com|in|org|net|co|edu))",
    re.IGNORECASE
)

# Indian Passport: 1 letter (excluding Q, X, Z in newer series, but historically [A-PR-WYZ]) followed by 7 digits
INDIAN_PASSPORT_REGEX = re.compile(r"(?<![A-Za-z0-9])([A-PR-WYZ][1-9]\d{6})(?![A-Za-z0-9])", re.IGNORECASE)

# Indian Driving Licence: State code + 2 digits + 4 digit year + 7 digits
INDIAN_DL_REGEX = re.compile(
    r"(?<![A-Za-z0-9])([A-Z]{2}[-\s]?\d{2}[-\s]?(?:19|20)\d{2}[-\s]?\d{7})(?![A-Za-z0-9])",
    re.IGNORECASE
)

# Indian Voter ID (EPIC): 3 letters followed by 7 digits
INDIAN_VOTER_ID_REGEX = re.compile(r"(?<![A-Za-z0-9])([A-Z]{3}[0-9]{7})(?![A-Za-z0-9])", re.IGNORECASE)

# Indian Vehicle Registration Number (RC)
INDIAN_VEHICLE_RC_REGEX = re.compile(
    r"(?<![A-Za-z0-9])([A-Z]{2}[-\s]?[0-9]{1,2}[-\s]?[A-Z]{1,3}[-\s]?[0-9]{4})(?![A-Za-z0-9])",
    re.IGNORECASE
)

# Indian GSTIN: 2-digit state code + 10-char PAN + 1 entity num + 'Z' + 1 check char
INDIAN_GSTIN_REGEX = re.compile(
    r"(?<![A-Za-z0-9])([0-3][0-9][A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z])(?![A-Za-z0-9])",
    re.IGNORECASE
)

def detect_indian_entities(text: str, page_number: int = 1) -> List[Dict[str, Any]]:
    """Detect Indian sensitive entities in provided text with contextual validation."""
    findings = []
    text_lower = text.lower()

    # 1. Aadhaar Number (Standard 12-digit)
    for match in AADHAAR_REGEX.finditer(text):
        val = match.group(1)
        raw_digits = re.sub(r"\D", "", val)
        if len(raw_digits) == 12:
            start, end = match.span(1)
            ctx_start = max(0, start - 45)
            ctx_end = min(len(text), end + 45)
            context = text_lower[ctx_start:ctx_end]
            
            is_valid_verhoeff = validate_verhoeff(raw_digits)
            has_keyword = any(k in context for k in [
                "aadhaar", "aadhar", "uid", "uidai", "unique identification",
                "mera aadhaar", "identity card", "adhaar"
            ])

            # False Positive Filtering:
            # If not passing Verhoeff AND has no context keyword, reject as random 12-digit number (barcode/serial)
            if not is_valid_verhoeff and not has_keyword:
                continue

            if is_valid_verhoeff and has_keyword:
                confidence = 0.98
            elif is_valid_verhoeff:
                confidence = 0.82
            else:
                # Has keyword but failed Verhoeff (potential OCR single digit misread)
                confidence = 0.65

            findings.append({
                "entity_type": "AADHAAR_NUMBER",
                "category": "Personal",
                "text": val,
                "masked_value": f"XXXX-XXXX-{raw_digits[-4:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": confidence,
                "severity": "CRITICAL",
                "detection_method": "VERHOEFF_CHECKSUM_VALIDATION",
                "explanation": f"Detected 12-digit Indian Aadhaar number with Verhoeff checksum validation {'(verified)' if is_valid_verhoeff else '(unverified/OCR misread candidate)'}."
            })

    # 2. Masked Aadhaar Number
    for match in MASKED_AADHAAR_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        digits = re.sub(r"\D", "", val)
        findings.append({
            "entity_type": "MASKED_AADHAAR",
            "category": "Personal",
            "text": val,
            "masked_value": f"XXXX-XXXX-{digits[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.95,
            "severity": "HIGH",
            "detection_method": "MASKED_AADHAAR_PATTERN",
            "explanation": "Detected Masked Aadhaar number retaining last 4 digits for identity verification."
        })

    # 3. PAN (Permanent Account Number)
    for match in PAN_REGEX.finditer(text):
        val = match.group(1).upper()
        start, end = match.span(1)
        fourth_char = val[3]
        
        ctx_start = max(0, start - 45)
        ctx_end = min(len(text), end + 45)
        context = text_lower[ctx_start:ctx_end]
        has_keyword = any(k in context for k in [
            "pan", "income tax", "permanent account", "nsdl", "utiitsl",
            "taxpayer", "form 16", "itr", "pan card", "pan no"
        ])

        # False-positive reduction:
        # 1. Reject common English dictionary words followed by digits (e.g. BATCH2024B, MODEL1234A) if no tax keywords
        COMMON_ENGLISH_PREFIXES = {
            "BATCH", "MODEL", "PARAM", "RESET", "TOTAL", "ORDER", "INDEX",
            "CHART", "LABEL", "CLASS", "TABLE", "CHECK", "ENTRY", "GROUP"
        }
        if val[:5] in COMMON_ENGLISH_PREFIXES and not has_keyword:
            continue

        # 2. If the 4th character is NOT an official PAN status char,
        # it is almost certainly a product code unless explicit PAN keywords exist
        if fourth_char not in VALID_PAN_4TH_CHARS:
            if not has_keyword:
                continue
            confidence = 0.70 # Potential OCR error
            status_desc = "Unusual status"
        else:
            status_desc = PAN_STATUS_DESC.get(fourth_char, "Standard")
            confidence = 0.98 if has_keyword else 0.88

        findings.append({
            "entity_type": "PAN_NUMBER",
            "category": "Financial",
            "text": val,
            "masked_value": f"{val[:2]}XXXXX{val[-2:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": confidence,
            "severity": "HIGH",
            "detection_method": "PAN_STRUCTURE_VALIDATION",
            "explanation": f"Detected 10-character Indian PAN number format ({status_desc} status)."
        })

    # 4. Indian Mobile Number
    for match in INDIAN_MOBILE_REGEX.finditer(text):
        val = match.group(0).strip()
        digits = re.sub(r"\D", "", val)
        if len(digits) >= 10:
            pure_10 = digits[-10:]
            # Discard repeated dummy phone numbers (e.g. 9999999999)
            if len(set(pure_10)) <= 2:
                continue

            start, end = match.span()
            ctx_start = max(0, start - 35)
            ctx_end = min(len(text), end + 35)
            context = text_lower[ctx_start:ctx_end]
            has_keyword = any(k in context for k in [
                "phone", "mobile", "contact", "call", "cell", "tel", "mob",
                "whatsapp", "sms", "reach", "ph no", "ph:"
            ])

            # False positive rejection for bare 10-digit numbers appearing in quantity/inventory contexts
            pure_digits = re.sub(r"\D", "", val)
            has_explicit_prefix = val.startswith("+91") or (val.startswith("91") and len(pure_digits) > 10) or (val.startswith("0") and len(pure_digits) > 10)
            QUANTITY_CONTEXT_WORDS = [
                "quantity", "qty", "units", "metric", "amount", "count",
                "total", "weight", "volume", "pieces", "pcs", "kg", "meters"
            ]
            if not has_explicit_prefix and not has_keyword and any(qw in context for qw in QUANTITY_CONTEXT_WORDS):
                continue

            confidence = 0.95 if has_keyword else 0.82

            findings.append({
                "entity_type": "PHONE_NUMBER",
                "category": "Personal",
                "text": val,
                "masked_value": f"+91-XXXXX-{pure_10[-4:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": confidence,
                "severity": "MEDIUM",
                "detection_method": "BOUNDARY_ENFORCED_MOBILE_REGEX",
                "explanation": "Detected Indian 10-digit mobile number with valid telecom prefix."
            })

    # 5. IFSC Code
    for match in IFSC_REGEX.finditer(text):
        val = match.group(1).upper()
        start, end = match.span(1)
        bank_prefix = val[:4]
        
        ctx_start = max(0, start - 40)
        ctx_end = min(len(text), end + 40)
        context = text_lower[ctx_start:ctx_end]
        has_keyword = any(k in context for k in [
            "ifsc", "bank", "branch", "rtgs", "neft", "imps", "account",
            "swift", "wire", "remit", "micr"
        ])
        is_known_bank = bank_prefix in KNOWN_BANK_PREFIXES

        # False positive filtering: If neither a known bank prefix nor banking keywords, reject
        if not is_known_bank and not has_keyword:
            continue

        confidence = 0.98 if (is_known_bank and has_keyword) else (0.90 if is_known_bank else 0.82)

        findings.append({
            "entity_type": "IFSC_CODE",
            "category": "Financial",
            "text": val,
            "masked_value": f"{val[:4]}0XXXXXX",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": confidence,
            "severity": "MEDIUM",
            "detection_method": "IFSC_ROUTING_VALIDATION",
            "explanation": f"Detected Indian Financial System Code (IFSC) for bank branch routing ({bank_prefix})."
        })

    # 6. UPI ID
    for match in UPI_REGEX.finditer(text):
        val = match.group(1)
        # Avoid matching email addresses that happen to have .com/.in
        if any(val.lower().endswith(dom) for dom in [".com", ".in", ".org", ".net", ".edu"]):
            continue
        start, end = match.span(1)
        findings.append({
            "entity_type": "UPI_ID",
            "category": "Financial",
            "text": val,
            "masked_value": f"{val[:3]}***@{val.split('@')[1]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.98,
            "severity": "MEDIUM",
            "detection_method": "UPI_VPA_PATTERN",
            "explanation": "Detected Indian Unified Payments Interface (UPI) virtual payment handle."
        })

    # 7. Indian Passport
    for match in INDIAN_PASSPORT_REGEX.finditer(text):
        val = match.group(1).upper()
        start, end = match.span(1)
        ctx_start = max(0, start - 40)
        ctx_end = min(len(text), end + 40)
        context = text_lower[ctx_start:ctx_end]
        has_keyword = any(k in context for k in [
            "passport", "republic of india", "travel document", "nationality",
            "passport no", "passport #", "visa", "immigration"
        ])
        # Requires context to prevent matching random 8-char codes
        if has_keyword:
            findings.append({
                "entity_type": "PASSPORT_NUMBER",
                "category": "Personal",
                "text": val,
                "masked_value": f"{val[0]}XXXXXX{val[-1]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.94,
                "severity": "CRITICAL",
                "detection_method": "PASSPORT_CONTEXTUAL_REGEX",
                "explanation": "Detected Indian Passport number with contextual confirmation."
            })

    # 8. Indian Driving Licence
    for match in INDIAN_DL_REGEX.finditer(text):
        val = match.group(1).upper()
        state_code = val[:2]
        # Validate state code
        if state_code not in INDIAN_STATE_CODES:
            continue

        start, end = match.span(1)
        ctx_start = max(0, start - 35)
        ctx_end = min(len(text), end + 35)
        context = text_lower[ctx_start:ctx_end]
        has_keyword = any(k in context for k in [
            "driving", "licence", "license", "dl no", "d/l", "transport",
            "morth", "rto", "driver"
        ])
        confidence = 0.96 if has_keyword else 0.88

        findings.append({
            "entity_type": "DRIVING_LICENCE",
            "category": "Personal",
            "text": val,
            "masked_value": f"{val[:4]}XXXXXXXXXXX",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": confidence,
            "severity": "HIGH",
            "detection_method": "DL_STATE_YEAR_PATTERN",
            "explanation": f"Detected Indian Driving Licence format for state '{state_code}'."
        })

    # 9. Voter ID (EPIC)
    for match in INDIAN_VOTER_ID_REGEX.finditer(text):
        val = match.group(1).upper()
        start, end = match.span(1)
        ctx_start = max(0, start - 40)
        ctx_end = min(len(text), end + 40)
        context = text_lower[ctx_start:ctx_end]
        has_keyword = any(k in context for k in [
            "voter", "election", "epic", "elector", "identity card",
            "constituency", "voter id", "eci"
        ])
        # Voter ID requires contextual confirmation to avoid matching invoice numbers
        if has_keyword:
            findings.append({
                "entity_type": "VOTER_ID",
                "category": "Personal",
                "text": val,
                "masked_value": f"{val[:3]}XXXX{val[-2:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.92,
                "severity": "HIGH",
                "detection_method": "VOTER_ID_CONTEXT_REGEX",
                "explanation": "Detected Indian Election Photo Identity Card (EPIC) Voter ID."
            })

    # 10. Indian Vehicle Registration Certificate (RC)
    for match in INDIAN_VEHICLE_RC_REGEX.finditer(text):
        val = match.group(1).upper()
        state_code = val[:2]
        if state_code not in INDIAN_STATE_CODES and not val.startswith("BH"):
            continue

        start, end = match.span(1)
        ctx_start = max(0, start - 40)
        ctx_end = min(len(text), end + 40)
        context = text_lower[ctx_start:ctx_end]
        has_keyword = any(k in context for k in [
            "vehicle", "car", "bike", "registration", "rc", "chassis",
            "motor", "rto", "plate", "licence plate", "reg no"
        ])
        # Requires context to prevent accidental match on alphanumeric strings
        if has_keyword:
            findings.append({
                "entity_type": "VEHICLE_REGISTRATION",
                "category": "Personal",
                "text": val,
                "masked_value": f"{val[:4]}XXXX{val[-2:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.90,
                "severity": "MEDIUM",
                "detection_method": "VEHICLE_RC_PATTERN",
                "explanation": f"Detected Indian Vehicle Registration Number (State: {state_code})."
            })

    # 11. Indian GSTIN
    for match in INDIAN_GSTIN_REGEX.finditer(text):
        val = match.group(1).upper()
        start, end = match.span(1)
        state_code = val[:2]
        pan_component = val[2:12]
        findings.append({
            "entity_type": "GSTIN",
            "category": "Financial",
            "text": val,
            "masked_value": f"{state_code}XXXXX{val[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.98,
            "severity": "HIGH",
            "detection_method": "GSTIN_STRUCTURE_VALIDATION",
            "explanation": f"Detected Indian Goods and Services Tax Identification Number (GSTIN) with embedded PAN {pan_component[:2]}***."
        })

    return findings
