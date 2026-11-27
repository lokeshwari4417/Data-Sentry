"""
Confidential & Security Credentials Recognizers
Detects Passwords, API Keys, JWT Tokens, Secret Keys, AWS Keys, Private Keys,
GitHub Tokens, OpenAI API Keys, Slack Tokens, and developer credentials.
"""
import re
from typing import List, Dict, Any

# JWT token regex: 3 base64url encoded parts separated by periods
JWT_REGEX = re.compile(r"(?<![A-Za-z0-9-_])(ey[A-Za-z0-9-_]{10,}\.[A-Za-z0-9-_]{10,}\.[A-Za-z0-9-_]{10,})(?![A-Za-z0-9-_])")

# AWS Access Key ID (starts with AKIA, ASIA, ABIA, ACCA)
AWS_KEY_REGEX = re.compile(r"(?<![A-Za-z0-9])((?:AKIA|ASIA|ABIA|ACCA)[A-Z0-9]{16})(?![A-Za-z0-9])")

# GitHub Personal Access Tokens (ghp_, gho_, ghu_, ghs_, ghr_)
GITHUB_TOKEN_REGEX = re.compile(r"(?<![A-Za-z0-9_])(gh[pousr]_[A-Za-z0-9_]{36,255})(?![A-Za-z0-9_])")

# Google API Key
GOOGLE_API_KEY_REGEX = re.compile(r"(?<![A-Za-z0-9-_])(AIza[0-9A-Za-z-_]{35,40})(?![A-Za-z0-9-_])")

# OpenAI API Keys
OPENAI_KEY_REGEX = re.compile(r"(?<![A-Za-z0-9_-])(sk-[a-zA-Z0-9]{20,}|sk-proj-[a-zA-Z0-9_\-]{20,})(?![A-Za-z0-9_-])")

# Slack Tokens
SLACK_TOKEN_REGEX = re.compile(r"(?<![A-Za-z0-9-])(xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24,34})(?![A-Za-z0-9-])")

# Generic API Key / Secret Key assignment patterns
SECRET_ASSIGN_REGEX = re.compile(
    r"""(?i)\b(api_key|apikey|secret_key|secretkey|access_token|auth_token|client_secret|private_key|password|passwd|db_password)\s*[:=]\s*['"]?([a-zA-Z0-9_\-.~!@#$%^&*+=]{8,80})['"]?"""
)

# RSA / OpenSSH / EC Private Key Header
PRIVATE_KEY_REGEX = re.compile(r"(-----BEGIN [A-Z\s]+ PRIVATE KEY-----[^-]+-----END [A-Z\s]+ PRIVATE KEY-----)")

# Dummy / placeholder values to ignore
IGNORED_SECRET_VALUES = {
    "none", "null", "undefined", "true", "false", "[redacted]", "********",
    "password", "secret", "your_api_key_here", "changeme", "example", "placeholder"
}

def detect_confidential_entities(text: str, page_number: int = 1) -> List[Dict[str, Any]]:
    findings = []

    # 1. JWT Tokens
    for match in JWT_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "JWT_TOKEN",
            "category": "Confidential",
            "text": val,
            "masked_value": f"{val[:10]}...[TRUNCATED_JWT]...{val[-6:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.99,
            "severity": "CRITICAL",
            "detection_method": "BASE64_JWT_SIGNATURE",
            "explanation": "Detected JSON Web Token (JWT) carrying serialized claims and potential authentication signatures."
        })

    # 2. AWS Access Key
    for match in AWS_KEY_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "AWS_ACCESS_KEY",
            "category": "Confidential",
            "text": val,
            "masked_value": f"{val[:4]}************{val[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.99,
            "severity": "CRITICAL",
            "detection_method": "CLOUD_CREDENTIAL_PATTERN",
            "explanation": "Detected Amazon Web Services (AWS) IAM Access Key ID."
        })

    # 3. GitHub Tokens
    for match in GITHUB_TOKEN_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "GITHUB_TOKEN",
            "category": "Confidential",
            "text": val,
            "masked_value": f"{val[:4]}****************{val[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.99,
            "severity": "CRITICAL",
            "detection_method": "TOKEN_PREFIX_MATCH",
            "explanation": "Detected GitHub Personal Access Token or OAuth credential."
        })

    # 4. Google API Key
    for match in GOOGLE_API_KEY_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "GOOGLE_API_KEY",
            "category": "Confidential",
            "text": val,
            "masked_value": f"AIza****************{val[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.99,
            "severity": "CRITICAL",
            "detection_method": "API_KEY_PATTERN",
            "explanation": "Detected Google Cloud / Firebase API Key."
        })

    # 5. OpenAI API Key
    for match in OPENAI_KEY_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "OPENAI_API_KEY",
            "category": "Confidential",
            "text": val,
            "masked_value": f"sk-****************{val[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.99,
            "severity": "CRITICAL",
            "detection_method": "AI_API_KEY_PATTERN",
            "explanation": "Detected OpenAI API Secret Key."
        })

    # 6. Slack Token
    for match in SLACK_TOKEN_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "SLACK_TOKEN",
            "category": "Confidential",
            "text": val,
            "masked_value": f"{val[:6]}****************{val[-4:]}",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.99,
            "severity": "CRITICAL",
            "detection_method": "SLACK_OAUTH_PATTERN",
            "explanation": "Detected Slack Bot or User OAuth Token."
        })

    # 7. Secret Key & Password assignments
    for match in SECRET_ASSIGN_REGEX.finditer(text):
        key_name = match.group(1)
        secret_val = match.group(2).strip()
        # Filter out placeholders and dummy values
        if secret_val.lower() in IGNORED_SECRET_VALUES:
            continue
        start, end = match.span(2)
        is_password = "pass" in key_name.lower()
        findings.append({
            "entity_type": "PLAINTEXT_PASSWORD" if is_password else "SECRET_KEY_CREDENTIAL",
            "category": "Confidential",
            "text": secret_val,
            "masked_value": f"****{secret_val[-2:]}" if len(secret_val) > 4 else "******",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 0.94,
            "severity": "CRITICAL",
            "detection_method": "ASSIGNMENT_ENTROPY_PATTERN",
            "explanation": f"Detected exposed {key_name} credential value in plaintext configuration."
        })

    # 8. Private Key blocks
    for match in PRIVATE_KEY_REGEX.finditer(text):
        val = match.group(1)
        start, end = match.span(1)
        findings.append({
            "entity_type": "PRIVATE_KEY_BLOCK",
            "category": "Confidential",
            "text": val,
            "masked_value": "-----BEGIN PRIVATE KEY-----\n[ENCRYPTED/SCRUBBED]\n-----END PRIVATE KEY-----",
            "start_char": start,
            "end_char": end,
            "page_number": page_number,
            "confidence": 1.0,
            "severity": "CRITICAL",
            "detection_method": "PKI_CERTIFICATE_PATTERN",
            "explanation": "Detected cryptographic Private Key block."
        })

    return findings
