"""
Unified Hybrid Sensitive Data Detector
Combines deterministic regex, Verhoeff/Luhn validation, contextual filters,
advanced overlap resolution, and Microsoft Presidio / spaCy NLP where available.
"""
import re
import logging
from typing import List, Dict, Any, Optional

from app.ai.recognizers.indian_entities import detect_indian_entities
from app.ai.recognizers.financial_entities import detect_financial_entities
from app.ai.recognizers.confidential_entities import detect_confidential_entities
from app.ai.recognizers.personal_entities import detect_personal_entities

logger = logging.getLogger("datasentry.detector")

# Optional Presidio & spaCy initialization with fast, lightweight configuration
_presidio_analyzer = None
try:
    from presidio_analyzer import AnalyzerEngine
    from presidio_analyzer.nlp_engine import NlpEngineProvider
    nlp_config = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]
    }
    nlp_engine = NlpEngineProvider(nlp_configuration=nlp_config).create_engine()
    _presidio_analyzer = AnalyzerEngine(nlp_engine=nlp_engine)
except Exception as e:
    logger.info(f"Presidio Analyzer custom config skipped ({e}). Fallback to direct NLP & regex engines.")

_spacy_nlp = None
try:
    import spacy
    _spacy_nlp = spacy.load("en_core_web_sm")
except Exception as e:
    try:
        import spacy
        _spacy_nlp = spacy.blank("en")
    except Exception:
        pass

# Contextual name patterns fallback when NLP models are minimal
# Requires explicit delimiter (:, =, -) and capitalized title-cased names
NAME_PREFIX_REGEX = re.compile(
    r"""\b(?:[Nn]ame|[Ee]mployee\s*[Nn]ame|[Cc]andidate|[Pp]atient|[Mm]r\.|[Mm]rs\.|[Mm]s\.|[Dd]r\.)\s*[:=\-]\s*([A-Z][a-z]{1,15}(?:\s+[A-Z][a-z]{1,15}){1,3})\b"""
)

# Technical, UI and configuration stopwords that spaCy NER sometimes misclassifies as person names
TECH_STOPWORDS = {
    "key", "keys", "token", "tokens", "iam", "api", "config", "password", "secret",
    "database", "server", "client", "host", "port", "code", "file", "page", "user",
    "admin", "status", "error", "message", "index", "document", "statement", "invoice",
    "account", "number", "sample", "test", "system", "service", "header", "footer",
    "title", "null", "true", "false", "undefined", "pan", "aadhaar", "ifsc", "upi",
    "passport", "licence", "license", "driving", "resident", "transport", "department",
    "republic", "india", "election", "commission", "driving licence"
}

def run_nlp_name_detection(text: str, page_number: int = 1) -> List[Dict[str, Any]]:
    findings = []
    
    # 1. spaCy NER for Person
    if _spacy_nlp and hasattr(_spacy_nlp, "pipe_names") and "ner" in _spacy_nlp.pipe_names:
        try:
            doc = _spacy_nlp(text[:10000]) # Cap to avoid timeouts on huge pages
            for ent in doc.ents:
                ent_clean = ent.text.strip()
                words_lower = set(ent_clean.lower().split())
                # Personal names must be purely alphabetic words and not contain digits, code characters, or tech keywords
                # In unstructured text without labels, authentic names contain at least first + last name (>= 2 tokens)
                if (
                    ent.label_ == "PERSON"
                    and len(ent_clean.split()) >= 2
                    and len(ent_clean) > 3
                    and re.match(r"^[A-Za-z\s.'-]+$", ent_clean)
                    and not any(ch.isdigit() or ch in "_=:{}/\\@" for ch in ent_clean)
                    and not words_lower.intersection(TECH_STOPWORDS)
                ):
                    findings.append({
                        "entity_type": "PERSON_NAME",
                        "category": "Personal",
                        "text": ent_clean,
                        "masked_value": f"{ent_clean[:1]}*** ***",
                        "start_char": ent.start_char,
                        "end_char": ent.end_char,
                        "page_number": page_number,
                        "confidence": 0.85,
                        "severity": "MEDIUM",
                        "detection_method": "SPACY_NER",
                        "explanation": f"Named Entity Recognition detected individual person name '{ent_clean}'."
                    })
        except Exception as ex:
            logger.warning(f"Error running spaCy NER: {ex}")

    # 2. Contextual Name Regex
    for match in NAME_PREFIX_REGEX.finditer(text):
        name_val = match.group(1).strip()
        start, end = match.span(1)
        if not any(f["start_char"] == start for f in findings):
            findings.append({
                "entity_type": "PERSON_NAME",
                "category": "Personal",
                "text": name_val,
                "masked_value": f"{name_val[:1]}*** ***",
                "start_char": start,
                "end_char": end,
                "page_number": page_number,
                "confidence": 0.90,
                "severity": "MEDIUM",
                "detection_method": "CONTEXTUAL_PREFIX_REGEX",
                "explanation": f"Detected personal name via direct title/label context '{name_val}'."
            })

    return findings

class SensitiveDataDetector:
    def __init__(self):
        self.presidio = _presidio_analyzer

    def detect_entities_in_text(self, text: str, page_number: int = 1) -> List[Dict[str, Any]]:
        """Run all recognizers on a given page text and deduplicate matches."""
        raw_detections: List[Dict[str, Any]] = []

        # 1. Deterministic Indian Identifiers (Aadhaar, Masked Aadhaar, PAN, Mobile, IFSC, UPI, DL, Passport, Voter, RC, GSTIN)
        raw_detections.extend(detect_indian_entities(text, page_number))

        # 2. Financial Identifiers (Credit/Debit Card with Luhn, Bank Acc, IBAN, CVV)
        raw_detections.extend(detect_financial_entities(text, page_number))

        # 3. Confidential Credentials (JWT, AWS, GitHub, OpenAI, Slack, Passwords, Private Keys)
        raw_detections.extend(detect_confidential_entities(text, page_number))

        # 4. Personal & Demographic (Email, DOB, IDs, MRN)
        raw_detections.extend(detect_personal_entities(text, page_number))

        # 5. NLP / Contextual Names
        raw_detections.extend(run_nlp_name_detection(text, page_number))

        # 6. Deduplicate & resolve overlapping spans
        deduplicated = self._resolve_overlaps(raw_detections)
        return deduplicated

    def _resolve_overlaps(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Sort detections and resolve overlaps using priority rules:
        - Specificity hierarchy:
          CRITICAL credentials & Cards & Aadhaar & PAN > Generic numbers & NLP names
        - Span coverage: Prefer longer enclosing span (e.g. +91 9876543210 over 9876543210)
        - Higher confidence
        """
        severity_weight = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        
        # Specificity weight gives priority to rigorously validated entities
        type_priority = {
            "PRIVATE_KEY_BLOCK": 10,
            "AWS_ACCESS_KEY": 9,
            "GITHUB_TOKEN": 9,
            "OPENAI_API_KEY": 9,
            "SLACK_TOKEN": 9,
            "GOOGLE_API_KEY": 9,
            "JWT_TOKEN": 9,
            "CREDIT_DEBIT_CARD": 8,
            "AADHAAR_NUMBER": 8,
            "MASKED_AADHAAR": 8,
            "PAN_NUMBER": 8,
            "GSTIN": 8,
            "IBAN": 8,
            "PASSPORT_NUMBER": 7,
            "DRIVING_LICENCE": 7,
            "VOTER_ID": 7,
            "VEHICLE_REGISTRATION": 7,
            "BANK_ACCOUNT_NUMBER": 6,
            "IFSC_CODE": 6,
            "UPI_ID": 6,
            "PHONE_NUMBER": 5,
            "EMAIL_ADDRESS": 5,
            "CARD_CVV": 5,
            "PLAINTEXT_PASSWORD": 5,
            "SECRET_KEY_CREDENTIAL": 5,
            "DATE_OF_BIRTH": 4,
            "EMPLOYEE_ID": 3,
            "STUDENT_ID": 3,
            "MEDICAL_MRN": 3,
            "PERSON_NAME": 2
        }

        # Sort: first by page_number, then start_char
        sorted_detections = sorted(
            detections,
            key=lambda d: (
                d["page_number"],
                d["start_char"],
                -type_priority.get(d["entity_type"], 1),
                -severity_weight.get(d["severity"], 1),
                -(d["end_char"] - d["start_char"]),
                -d["confidence"]
            )
        )

        resolved: List[Dict[str, Any]] = []
        for det in sorted_detections:
            overlap_index = -1
            for idx, existing in enumerate(resolved):
                if existing["page_number"] == det["page_number"]:
                    # Overlap occurs if spans intersect
                    if not (det["end_char"] <= existing["start_char"] or det["start_char"] >= existing["end_char"]):
                        overlap_index = idx
                        break

            if overlap_index == -1:
                resolved.append(det)
            else:
                existing = resolved[overlap_index]
                existing_prio = type_priority.get(existing["entity_type"], 1)
                det_prio = type_priority.get(det["entity_type"], 1)

                # If the new candidate has strictly higher priority, replace
                if det_prio > existing_prio:
                    resolved[overlap_index] = det
                elif det_prio == existing_prio:
                    # If same priority, prefer the longer span
                    if (det["end_char"] - det["start_char"]) > (existing["end_char"] - existing["start_char"]):
                        resolved[overlap_index] = det
                    elif det["confidence"] > existing["confidence"]:
                        resolved[overlap_index] = det

        return resolved

detector = SensitiveDataDetector()
