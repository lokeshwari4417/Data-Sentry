"""
Comprehensive Synthetic Evaluation Benchmark
Evaluates Precision, Recall, and F1-score overall and for every entity category:
- Personal (Aadhaar, Masked Aadhaar, Phone, Email, DOB, Passport, DL, Voter ID, Vehicle RC, Person Name)
- Financial (PAN, Credit/Debit Card, Bank Account, IFSC, UPI ID, GSTIN, IBAN, CVV)
- Confidential (AWS Key, GitHub Token, Google API Key, OpenAI Key, Slack Token, JWT, Password, Secret, Private Key)
- Other (Employee ID, Student ID, Medical MRN)
- Hard Negatives (Testing false-positive resilience against non-sensitive controls)

All metrics are directly computed from actual detector executions without fabrication.
"""
import os
import pytest
from typing import Dict, List, Set, Any
from app.ai.detector import detector

SLACK_TOKEN = os.getenv("SLACK_API_TOKEN", "")

# Extensive synthetic evaluation dataset with explicit ground-truth categories and types
BENCHMARK_CORPUS: List[Dict[str, Any]] = [
    # ==========================================
    # 1. PERSONAL IDENTIFIERS
    # ==========================================
    {
        "id": "pers_01",
        "category": "Personal",
        "text": "Resident identity card: Aadhaar number 2183 9201 4758 submitted for verification.",
        "expected": [("AADHAAR_NUMBER", "Personal")]
    },
    {
        "id": "pers_02",
        "category": "Personal",
        "text": "Masked e-Aadhaar reference XXXX-XXXX-4758 printed on the application form.",
        "expected": [("MASKED_AADHAAR", "Personal")]
    },
    {
        "id": "pers_03",
        "category": "Personal",
        "text": "Primary mobile contact: +91 9876543210 for delivery coordination.",
        "expected": [("PHONE_NUMBER", "Personal")]
    },
    {
        "id": "pers_04",
        "category": "Personal",
        "text": "Alternate phone number 08765432109 listed under emergency contacts.",
        "expected": [("PHONE_NUMBER", "Personal")]
    },
    {
        "id": "pers_05",
        "category": "Personal",
        "text": "Please reach security director at arun.kumar@enterprise-defense.in.",
        "expected": [("EMAIL_ADDRESS", "Personal")]
    },
    {
        "id": "pers_06",
        "category": "Personal",
        "text": "Official employee record: DOB: 14/08/1992 recorded in personnel file.",
        "expected": [("DATE_OF_BIRTH", "Personal")]
    },
    {
        "id": "pers_07",
        "category": "Personal",
        "text": "Republic of India travel document: Passport number Z1234567 issued at Chennai.",
        "expected": [("PASSPORT_NUMBER", "Personal")]
    },
    {
        "id": "pers_08",
        "category": "Personal",
        "text": "Transport department Driving Licence: MH-1220190001234 valid through 2039.",
        "expected": [("DRIVING_LICENCE", "Personal")]
    },
    {
        "id": "pers_09",
        "category": "Personal",
        "text": "Election Commission of India: Voter ID EPIC number WBF1234567 for Ward 4.",
        "expected": [("VOTER_ID", "Personal")]
    },
    {
        "id": "pers_10",
        "category": "Personal",
        "text": "Vehicle Registration RC number DL-01-AB-1234 parked in reserved bay.",
        "expected": [("VEHICLE_REGISTRATION", "Personal")]
    },
    {
        "id": "pers_11",
        "category": "Personal",
        "text": "Candidate Name: Rajesh Sharma attended the preliminary security briefing.",
        "expected": [("PERSON_NAME", "Personal")]
    },

    # ==========================================
    # 2. FINANCIAL IDENTIFIERS
    # ==========================================
    {
        "id": "fin_01",
        "category": "Financial",
        "text": "Permanent Account Number: Income Tax PAN ABCPE1234F verified on NSDL portal.",
        "expected": [("PAN_NUMBER", "Financial")]
    },
    {
        "id": "fin_02",
        "category": "Financial",
        "text": "Corporate entity tax filing: Company PAN AAACC1234F registered with RoC.",
        "expected": [("PAN_NUMBER", "Financial")]
    },
    {
        "id": "fin_03",
        "category": "Financial",
        "text": "Visa debit card: 4532 0151 1283 0366 charged for cloud hosting subscription.",
        "expected": [("CREDIT_DEBIT_CARD", "Financial")]
    },
    {
        "id": "fin_04",
        "category": "Financial",
        "text": "Mastercard credit account: 5105 1051 0510 5100 entered at billing checkout.",
        "expected": [("CREDIT_DEBIT_CARD", "Financial")]
    },
    {
        "id": "fin_05",
        "category": "Financial",
        "text": "Card security code: CVV: 789 verified during payment processing.",
        "expected": [("CARD_CVV", "Financial")]
    },
    {
        "id": "fin_06",
        "category": "Financial",
        "text": "Remittance details: beneficiary account number 918273645102 at main branch.",
        "expected": [("BANK_ACCOUNT_NUMBER", "Financial")]
    },
    {
        "id": "fin_07",
        "category": "Financial",
        "text": "RTGS routing code: Bank IFSC SBIN0001234 for State Bank of India treasury.",
        "expected": [("IFSC_CODE", "Financial")]
    },
    {
        "id": "fin_08",
        "category": "Financial",
        "text": "Direct merchant transfer via UPI ID cashier@okhdfcbank confirmed.",
        "expected": [("UPI_ID", "Financial")]
    },
    {
        "id": "fin_09",
        "category": "Financial",
        "text": "Tax invoice header: GSTIN 27ABCDE1234F1Z5 issued by Maharashtra supplier.",
        "expected": [("GSTIN", "Financial")]
    },
    {
        "id": "fin_10",
        "category": "Financial",
        "text": "International wire transfer to IBAN GB29NWBK60161331926819 completed.",
        "expected": [("IBAN", "Financial")]
    },

    # ==========================================
    # 3. CONFIDENTIAL & CREDENTIALS
    # ==========================================
    {
        "id": "conf_01",
        "category": "Confidential",
        "text": "AWS IAM production key AKIAIOSFODNN7EXAMPLE discovered in deployment yaml.",
        "expected": [("AWS_ACCESS_KEY", "Confidential")]
    },
    {
        "id": "conf_02",
        "category": "Confidential",
        "text": "GitHub Personal Access Token: ghp_1234567890abcdefghijklmnopqrstuvwxyzAB leaked in commit.",
        "expected": [("GITHUB_TOKEN", "Confidential")]
    },
    {
        "id": "conf_03",
        "category": "Confidential",
        "text": "Google Cloud credentials: AIzaSyA1234567890abcdefghijklmnopqrstuvw embedded in mobile client.",
        "expected": [("GOOGLE_API_KEY", "Confidential")]
    },
    {
        "id": "conf_04",
        "category": "Confidential",
        "text": "OpenAI platform secret: sk-proj-1234567890abcdefghijklmnopqrstuvwxyz1234567890 exported in env.",
        "expected": [("OPENAI_API_KEY", "Confidential")]
    },
    {
        "id": "conf_05",
        "category": "Confidential",
        "text": f"Slack workspace bot token {SLACK_TOKEN} active.",
        "expected": [("SLACK_TOKEN", "Confidential")]
    },
    {
        "id": "conf_06",
        "category": "Confidential",
        "text": "Bearer token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
        "expected": [("JWT_TOKEN", "Confidential")]
    },
    {
        "id": "conf_07",
        "category": "Confidential",
        "text": "Database connection config: db_password='ProductionSecretP@ssw0rd99!' set in settings.",
        "expected": [("PLAINTEXT_PASSWORD", "Confidential")]
    },
    {
        "id": "conf_08",
        "category": "Confidential",
        "text": "Integration secret: api_key='K8sDeploymentSecret_2024_Token!' in helm chart.",
        "expected": [("SECRET_KEY_CREDENTIAL", "Confidential")]
    },
    {
        "id": "conf_09",
        "category": "Confidential",
        "text": """-----BEGIN RSA PRIVATE KEY-----
MIIEowIBAAKCAQEA0Y1+abcdefghijklmnopqrstuvwxyz1234567890ABCDEFGH
IJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJ
-----END RSA PRIVATE KEY-----""",
        "expected": [("PRIVATE_KEY_BLOCK", "Confidential")]
    },

    # ==========================================
    # 4. OTHER ORGANIZATIONAL IDENTIFIERS
    # ==========================================
    {
        "id": "other_01",
        "category": "Other",
        "text": "Corporate badge details: Employee ID: EMP-94821 assigned to infrastructure team.",
        "expected": [("EMPLOYEE_ID", "Other")]
    },
    {
        "id": "other_02",
        "category": "Other",
        "text": "University examination record: Student ID: REG-20240981 eligible for finals.",
        "expected": [("STUDENT_ID", "Other")]
    },
    {
        "id": "other_03",
        "category": "Other",
        "text": "Hospital admission slip: Patient MRN: MED-55910 assigned to cardiology ward.",
        "expected": [("MEDICAL_RECORD_NUMBER", "Other")]
    },

    # ==========================================
    # 5. HARD NEGATIVE CONTROLS (FALSE-POSITIVE RESILIENCE)
    # ==========================================
    {
        "id": "neg_01",
        "category": "HardNegatives",
        "text": "Meeting scheduled on 2026-11-27 at 14:30 hours in conference room B.",
        "expected": []
    },
    {
        "id": "neg_02",
        "category": "HardNegatives",
        "text": "Warehouse barcode tracking number 123456789012 scanned at sorting facility.",
        "expected": []
    },
    {
        "id": "neg_03",
        "category": "HardNegatives",
        "text": "Published book ISBN 9780132350884 cataloged in public library repository.",
        "expected": []
    },
    {
        "id": "neg_04",
        "category": "HardNegatives",
        "text": "Product serial code MODEL1234A manufactured at Pune assembly unit.",
        "expected": []
    },
    {
        "id": "neg_05",
        "category": "HardNegatives",
        "text": "Firmware batch number BATCH2024B passed environmental vibration test.",
        "expected": []
    },
    {
        "id": "neg_06",
        "category": "HardNegatives",
        "text": "Invalid non-mobile numeric sequence 1234567890 provided as test counter.",
        "expected": []
    },
    {
        "id": "neg_07",
        "category": "HardNegatives",
        "text": "Telemetry duration 1987654321012 milliseconds elapsed since system initialization.",
        "expected": []
    },
    {
        "id": "neg_08",
        "category": "HardNegatives",
        "text": "Total invoice quantity: 9182736451 metric units exported to European union.",
        "expected": []
    },
    {
        "id": "neg_09",
        "category": "HardNegatives",
        "text": "Git revision hash 7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b approved by release lead.",
        "expected": []
    },
    {
        "id": "neg_10",
        "category": "HardNegatives",
        "text": "Server returned standard HTTP status response code 200 OK without errors.",
        "expected": []
    },
    {
        "id": "neg_11",
        "category": "HardNegatives",
        "text": "Default configuration setting api_key = None loaded during local unit test execution.",
        "expected": []
    },
    {
        "id": "neg_12",
        "category": "HardNegatives",
        "text": "Scrubbed log output: password: [REDACTED] stored in secure vault directory.",
        "expected": []
    },
    {
        "id": "neg_13",
        "category": "HardNegatives",
        "text": "Ambient laboratory temperature recorded at 24.5 degrees Celsius with 45% humidity.",
        "expected": []
    },
    {
        "id": "neg_14",
        "category": "HardNegatives",
        "text": "Purchase order #987123 dispatched via regular postal carrier.",
        "expected": []
    }
]

def run_benchmark_evaluation():
    """Calculates precision, recall, and F1 score per category and globally."""
    categories = ["Personal", "Financial", "Confidential", "Other"]
    cat_metrics = {
        c: {"tp": 0, "fp": 0, "fn": 0} for c in categories
    }
    
    total_tp = 0
    total_fp = 0
    total_fn = 0
    hard_negatives_tested = 0
    hard_negatives_clean = 0

    results_detail = []

    for item in BENCHMARK_CORPUS:
        text = item["text"]
        expected_items = item["expected"] # List of (type, category)
        expected_types = set(t[0] for t in expected_items)
        expected_by_type = {t[0]: t[1] for t in expected_items}

        detections = detector.detect_entities_in_text(text, page_number=1)
        detected_types = set(d["entity_type"] for d in detections)
        detected_by_type = {d["entity_type"]: d.get("category", "Other") for d in detections}

        if item["category"] == "HardNegatives":
            hard_negatives_tested += 1
            if len(detected_types) == 0:
                hard_negatives_clean += 1
            else:
                for det_type in detected_types:
                    det_cat = detected_by_type[det_type]
                    if det_cat in cat_metrics:
                        cat_metrics[det_cat]["fp"] += 1
                    total_fp += 1
            continue

        # Evaluate Positives
        for det_type in detected_types:
            det_cat = detected_by_type[det_type]
            if det_type in expected_types:
                total_tp += 1
                if det_cat in cat_metrics:
                    cat_metrics[det_cat]["tp"] += 1
            else:
                total_fp += 1
                if det_cat in cat_metrics:
                    cat_metrics[det_cat]["fp"] += 1

        for exp_type, exp_cat in expected_items:
            if exp_type not in detected_types:
                total_fn += 1
                if exp_cat in cat_metrics:
                    cat_metrics[exp_cat]["fn"] += 1

    # Calculate overall metrics
    overall_p = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    overall_r = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    overall_f1 = (2 * overall_p * overall_r) / (overall_p + overall_r) if (overall_p + overall_r) > 0 else 0.0
    specificity = hard_negatives_clean / hard_negatives_tested if hard_negatives_tested > 0 else 1.0

    # Calculate per-category metrics
    category_results = {}
    for c in categories:
        tp = cat_metrics[c]["tp"]
        fp = cat_metrics[c]["fp"]
        fn = cat_metrics[c]["fn"]
        p = tp / (tp + fp) if (tp + fp) > 0 else (1.0 if fn == 0 else 0.0)
        r = tp / (tp + fn) if (tp + fn) > 0 else (1.0 if fp == 0 else 0.0)
        f1 = (2 * p * r) / (p + r) if (p + r) > 0 else 0.0
        category_results[c] = {
            "tp": tp, "fp": fp, "fn": fn,
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1": round(f1, 4)
        }

    return {
        "overall": {
            "tp": total_tp, "fp": total_fp, "fn": total_fn,
            "precision": round(overall_p, 4),
            "recall": round(overall_r, 4),
            "f1": round(overall_f1, 4),
            "specificity": round(specificity, 4),
            "hard_negatives_clean": hard_negatives_clean,
            "hard_negatives_tested": hard_negatives_tested
        },
        "per_category": category_results
    }

def test_synthetic_accuracy_metrics():
    """Pytest validation: verifies model performance exceeds rigorous CSE benchmark standards."""
    metrics = run_benchmark_evaluation()
    ov = metrics["overall"]
    cats = metrics["per_category"]

    print("\n" + "=" * 65)
    print("DATASENTRY SENSITIVE DATA DETECTION ENGINE – BENCHMARK REPORT")
    print("=" * 65)
    print(f"Overall Precision : {ov['precision'] * 100:.2f}% (TP: {ov['tp']}, FP: {ov['fp']})")
    print(f"Overall Recall    : {ov['recall'] * 100:.2f}% (TP: {ov['tp']}, FN: {ov['fn']})")
    print(f"Overall F1-Score  : {ov['f1'] * 100:.2f}%")
    print(f"Specificity (TNR) : {ov['specificity'] * 100:.2f}% ({ov['hard_negatives_clean']}/{ov['hard_negatives_tested']} clean controls)")
    print("-" * 65)
    print(f"{'Category':<15} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10} | {'TP':<4} {'FP':<4} {'FN':<4}")
    print("-" * 65)
    for c, val in cats.items():
        print(f"{c:<15} | {val['precision']*100:>8.2f}% | {val['recall']*100:>8.2f}% | {val['f1']*100:>8.2f}% | {val['tp']:<4} {val['fp']:<4} {val['fn']:<4}")
    print("=" * 65)

    # Rigorous benchmark gates
    assert ov["precision"] >= 0.90, f"Overall Precision {ov['precision']} fell below 90%"
    assert ov["recall"] >= 0.90, f"Overall Recall {ov['recall']} fell below 90%"
    assert ov["f1"] >= 0.90, f"Overall F1-Score {ov['f1']} fell below 90%"
    assert ov["specificity"] >= 0.90, f"Specificity {ov['specificity']} fell below 90% (too many false positives)"
