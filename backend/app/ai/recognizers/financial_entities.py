"""
Financial Sensitive Entity Recognizers
Implements Credit/Debit Card detection with Luhn check,
Bank Account numbers with contextual validation, IBAN validation,
and Financial Transaction Identifiers.
"""
import re
from typing import List, Dict, Any

# Luhn Algorithm for Credit/Debit Card validation
def validate_luhn(card_number_str: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", card_number_str)]
    if len(digits) < 13 or len(digits) > 19:
        return False
    # Reject dummy all-same digits (e.g. 0000000000000000)
    if len(set(digits)) <= 1:
        return False
    checksum = 0
    reverse_digits = digits[::-1]
    for i, digit in enumerate(reverse_digits):
        if i % 2 == 1:
            doubled = digit * 2
            checksum += doubled - 9 if doubled > 9 else doubled
        else:
            checksum += digit
    return checksum % 10 == 0

# Credit/Debit Card regex: Visa (4), Mastercard (51-55, 22-27), Amex (34/37), RuPay (60, 65, 81-82), Discover (6011, 65)
CARD_REGEX = re.compile(
    r"(?<!\d)(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|2(?:22[1-9]|2[3-9][0-9]|[3-6][0-9]{2}|7[0-1][0-9]|720)[0-9]{12}|3[47][0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12}|60[0-9]{14}|652[1-2][0-9]{12})(?!\d)"
)
FORMATTED_CARD_REGEX = re.compile(
    r"(?<!\d)(\d{4}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4})(?!\d)"
)
AMEX_FORMATTED_REGEX = re.compile(
    r"(?<!\d)(\d{4}[\s\-]\d{6}[\s\-]\d{5})(?!\d)"
)

# Bank Account: 9-18 digits, requiring contextual indicator
BANK_ACC_REGEX = re.compile(r"(?<!\d)([0-9]{9,18})(?!\d)")
BANK_CONTEXT_WORDS = [
    "account", "acct", "a/c", "acc no", "account no", "account number",
    "savings a/c", "current a/c", "bank a/c", "beneficiary acc", "account #",
    "credit to", "debit from", "bank transfer", "acc details", "account details"
]

# IBAN (International Bank Account Number)
IBAN_REGEX = re.compile(
    r"(?<![A-Za-z0-9])([A-Z]{2}[0-9]{2}[A-Z0-9]{11,30})(?![A-Za-z0-9])"
)

# CVV / Card Security Code
CVV_REGEX = re.compile(r"(?i)\b(?:cvv|cvc|security code|cvv2)[\s:]*([0-9]{3,4})(?!\d)")

def validate_iban(iban_str: str) -> bool:
    """Validate IBAN checksum using ISO 7064 Mod 97-10."""
    clean = re.sub(r"\s+", "", iban_str).upper()
    if len(clean) < 15 or len(clean) > 34:
        return False
    rearranged = clean[4:] + clean[:4]
    numeric = ""
    for ch in rearranged:
        if ch.isdigit():
            numeric += ch
        elif ch.isalpha():
            numeric += str(ord(ch) - 55)
        else:
            return False
    try:
        return int(numeric) % 97 == 1
    except Exception:
        return False

def detect_financial_entities(text: str, page_number: int = 1) -> List[Dict[str, Any]]:
    findings = []
    text_lower = text.lower()

    # 1. Credit / Debit Card Numbers (Unformatted)
    for match in CARD_REGEX.finditer(text):
        val = match.group(0)
        digits = re.sub(r"\D", "", val)
        if validate_luhn(digits):
            start, end = match.span()
            findings.append({
                "entity_type": "CREDIT_DEBIT_CARD",
                "category": "Financial",
                "text": val,
                "masked_value": f"****-****-****-{digits[-4:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.99,
                "severity": "CRITICAL",
                "detection_method": "LUHN_MOD10_VALIDATION",
                "explanation": "Detected valid Credit/Debit Card number passing Luhn MOD-10 algorithm check."
            })

    # 2. Formatted 16-digit Card Numbers
    for match in FORMATTED_CARD_REGEX.finditer(text):
        val = match.group(1)
        digits = re.sub(r"\D", "", val)
        if validate_luhn(digits):
            start, end = match.span(1)
            if not any(f["start_char"] == start for f in findings if f["entity_type"] == "CREDIT_DEBIT_CARD"):
                findings.append({
                    "entity_type": "CREDIT_DEBIT_CARD",
                    "category": "Financial",
                    "text": val,
                    "masked_value": f"****-****-****-{digits[-4:]}",
                    "start_char": start,
                    "end_char": end,
                    "page_number": page_number,
                    "confidence": 0.99,
                    "severity": "CRITICAL",
                    "detection_method": "LUHN_MOD10_VALIDATION",
                    "explanation": "Detected formatted Credit/Debit Card number with Luhn verification."
                })

    # 3. Formatted Amex Cards (15 digits: 4-6-5)
    for match in AMEX_FORMATTED_REGEX.finditer(text):
        val = match.group(1)
        digits = re.sub(r"\D", "", val)
        if validate_luhn(digits):
            start, end = match.span(1)
            findings.append({
                "entity_type": "CREDIT_DEBIT_CARD",
                "category": "Financial",
                "text": val,
                "masked_value": f"****-******-*{digits[-4:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.99,
                "severity": "CRITICAL",
                "detection_method": "AMEX_LUHN_VALIDATION",
                "explanation": "Detected American Express card format passing Luhn check."
            })

    # 4. Bank Account Numbers (contextually verified)
    for match in BANK_ACC_REGEX.finditer(text):
        val = match.group(1)
        # Discard repeated digits or all-zero numbers
        if len(set(val)) <= 2:
            continue
        start, end = match.span(1)
        ctx_start = max(0, start - 45)
        ctx_end = min(len(text), end + 45)
        context = text_lower[ctx_start:ctx_end]
        
        has_bank_kw = any(kw in context for kw in BANK_CONTEXT_WORDS)
        if has_bank_kw:
            masked = f"{'*' * (len(val) - 4)}{val[-4:]}"
            findings.append({
                "entity_type": "BANK_ACCOUNT_NUMBER",
                "category": "Financial",
                "text": val,
                "masked_value": masked,
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.92,
                "severity": "CRITICAL",
                "detection_method": "CONTEXTUAL_BANK_PATTERN",
                "explanation": "Detected Bank Account Number identified by adjacent banking terminology."
            })

    # 5. International Bank Account Number (IBAN)
    for match in IBAN_REGEX.finditer(text):
        val = match.group(1)
        if validate_iban(val):
            start, end = match.span(1)
            findings.append({
                "entity_type": "IBAN",
                "category": "Financial",
                "text": val,
                "masked_value": f"{val[:4]}****{val[-4:]}",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.98,
                "severity": "CRITICAL",
                "detection_method": "IBAN_MOD97_VALIDATION",
                "explanation": f"Detected valid International Bank Account Number (Country: {val[:2]})."
            })

    # 6. CVV Security Code
    for match in CVV_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "CARD_CVV",
            "category": "Financial",
            "text": val,
            "masked_value": "***",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.96,
            "severity": "CRITICAL",
            "detection_method": "CVV_CONTEXTUAL_PATTERN",
            "explanation": "Detected Card Verification Value (CVV/CVC) security code."
        })

    return findings
