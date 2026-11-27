# DataSentry – Intelligent Personal Data Protection Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-teal.svg)](https://fastapi.tiangolo.com/)
[![React 19](https://img.shields.io/badge/React-19.0+-61DAFB.svg)](https://react.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-v4.0-38B2AC.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/QA%20Tests-13%20Passed%20(100%25)-brightgreen.svg)]()

> **"Your Documents. Your Privacy. Your Control."**
> A local-first, on-device document privacy platform designed for individual users. Detect personally identifiable information (PII), Indian identity documents, financial numbers, and confidential credentials, calculate an explainable privacy risk score, permanently sanitize documents, and verify that redacted content is 100% unrecoverable before sharing.

---

## 1. Product Vision & Single-User Architecture

DataSentry operates as an **individual, on-device document privacy vault**.
- **No Login or Accounts Required**: The platform is local-first. Users open the application and immediately enter the dashboard.
- **100% On-Device Processing**: No documents, text streams, or metadata are ever transmitted to third-party generative AI models or remote cloud servers.
- **Localhost Binding**: The application backend is bound strictly to `127.0.0.1:8000` by default.
- **Dedicated Storage Structure**: All database tables, original files, sanitized outputs, and audit logs are maintained in an organized local folder: `DataSentryData/`.

```
DataSentryData/
├── database/
│   └── datasentry.db          # Local SQLite vault database
├── documents/
│   └── originals/             # Ingested PDF, DOCX, and image documents
├── processed/
│   └── redacted/              # Cryptographically sanitized output documents
├── reports/                   # White-and-blue PDF compliance audit certificates
├── temporary/                 # Intermediate extraction cache (auto-cleared)
└── logs/                      # System activity & tamper-evident audit trail
```

---

## 2. Design System: Premium White & Blue SaaS

The entire platform has been designed with a modern, high-contrast, professional White and Blue aesthetic:

| Element | Color Hex | Visual Purpose |
| :--- | :--- | :--- |
| **Primary Blue** | `#2563EB` | Primary action buttons, active sidebar pills, progress bars |
| **Secondary Blue** | `#3B82F6` | Accent states, hover borders, focus rings |
| **Light Blue** | `#EFF6FF` | Card highlights, badge backgrounds, dropzone active hover |
| **Background** | `#F8FAFC` | Clean, soft light-grey application canvas |
| **Card Background** | `#FFFFFF` | Pure white cards with subtle `#E2E8F0` borders and soft shadows |
| **Main Text** | `#0F172A` | High-contrast dark slate typography |
| **Secondary Text** | `#64748B` | Subtitles, metadata, file details, and timestamps |
| **Success / Verified** | `#16A34A` | Zero-leak certification, passing verification checks |
| **Warning** | `#F59E0B` | Moderate privacy risks, medium severity findings |
| **Critical Danger** | `#DC2626` | High-risk documents, credential alerts, destructive purge actions |

---

## 3. Core Modules & User Journey

1. **Dashboard (Overview)**: Real-time telemetry, 5 metric cards (Scanned, Entities Detected, High-Risk Files, Protected Files, Average Risk Score), Recharts risk distribution pie chart, category breakdown bar chart, live local storage allocation widget, and recent audit activity stream.
2. **Scan Document (`/upload`)**: Drag-and-drop dropzone supporting PDF, Word (`.docx`), and scanned images (`.png`, `.jpg`, `.jpeg`, `.tiff`). Multi-phase visual progress indicator with air-gapped deterministic validation.
3. **Risk Analysis (`/documents/:id`)**: Comprehensive findings breakdown with live category filters (`Personal`, `Financial`, `Confidential`, `Other`), severity weights, explainable mathematical privacy risk score, interactive monospace text inspector with pagination, and custom sensitive pattern designation modal.
4. **Redaction Studio (`/documents/:id/redact`)**: Side-by-side comparison between source text and simulated scrubbed output. 4 selectable masking styles:
   - **Solid Black Box**: Destructive black rectangle over bounding box.
   - **Token Replacement**: Replaces character runs with `[REDACTED]`.
   - **Category Label**: Replaces with `[AADHAAR_REDACTED]`, `[PAN_REDACTED]`, etc.
   - **Custom Solid Color**: User-chosen opaque mask color.
5. **Forensic Verification (`/documents/:id/verification`)**: 5-point automated post-redaction verification suite certifying that target strings are completely purged from text extraction streams, XML nodes, OCR layers, and document metadata.
6. **My Documents (`/documents`)**: Data table with live search, file format chips, risk level badges, findings count, quick inspection, direct download, and deletion.
7. **Compliance Reports (`/reports`)**: Official PDF compliance audit certificates formatted with clean styling and verification seals.
8. **Audit Trail (`/history`)**: Chronological, tamper-evident record of all system events.
9. **Vault Settings (`/settings`)**: Preference configuration, live storage breakdown across `DataSentryData/`, "Clear Temporary Files", "Export Vault Backup" (ZIP download), "Restore Backup" (ZIP upload), and "Reset All Vault Data" modal.

---

## 4. Sensitive Information Detection Engine

DataSentry combines deterministic checksum validators, regular expression patterns, and Presidio NLP:
- **Indian National Identifiers**:
  - **Aadhaar Number**: 12-digit format with Verhoeff algorithm checksum validation.
  - **Permanent Account Number (PAN)**: 10-character alphanumeric syntax (`[A-Z]{5}[0-9]{4}[A-Z]{1}`) with 4th-character entity validation.
  - **Voter ID (EPIC)**: Standard Election Commission of India 3-letter prefix syntax.
  - **Driving Licence (DL)**: State-code prefix and issuance year format.
  - **Passport Number**: Ministry of External Affairs format.
- **Financial & Banking Identifiers**:
  - **Bank Account Numbers & RBI IFSC Codes**: 11-character RBI IFSC branch validator.
  - **UPI Virtual Payment Addresses (VPA)**: Standard `@okaxis`, `@okhdfcbank`, `@paytm`, etc.
  - **Credit / Debit Cards**: 13–19 digit cards validated against the Luhn checksum algorithm.
- **Confidential Credentials & Developer Secrets**:
  - API Keys (OpenAI `sk-...`, AWS Access Keys `AKIA...`, Google Cloud Keys, GitHub tokens `ghp_...`).
  - Private Keys (`BEGIN RSA PRIVATE KEY`, PGP blocks, JWT tokens).
- **Personal Contact Details**:
  - Email addresses, Indian mobile phone numbers (+91), physical addresses, and individual names.

---

## 5. 5-Point Forensic Verification Suite

A document is **NEVER** marked safe if any check fails:
1. **File Integrity & Reopening Check**: Verifies that the sanitized document is structurally sound, valid, and opens in readers without corruption.
2. **Text Extraction Re-Scan**: Extracts the entire plain text stream of the redacted output and confirms zero targeted strings are present.
3. **Raw Object Stream & Low-Level XML Check**: Inspects PDF content streams and Word OpenXML `<w:t>` runs to confirm fragmented words are not recoverable.
4. **Metadata & Exif Sanitization**: Verifies that document title, author, subject, link annotations (`mailto:`), and raw XMP packets are purged.
5. **Incremental Revision & Attachment Scrubbing**: Verifies that the document was serialized with PyMuPDF `garbage=4` (no previous versions or incremental PDF revision tails).

---

## 6. How to Run DataSentry Locally

### Prerequisites
- Python 3.11 or higher
- Node.js 18+ and npm
- Tesseract OCR (optional, for scanned image OCR)

### 1. Start the Backend
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate   # On Windows
# source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server on localhost:8000
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Backend API interactive documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Start the Frontend
```bash
# In a new terminal, navigate to frontend directory
cd frontend

# Install npm dependencies
npm install

# Start Vite development server
npm run dev
```
Open your browser at `http://localhost:5173/`. You will enter the DataSentry Dashboard directly.

---

## 7. Automated Test Suite & Verification Results

DataSentry includes a comprehensive end-to-end QA audit test suite that runs directly against the live backend (`backend/tests/single_user_e2e_qa.py`).

To run the audit suite:
```bash
.\backend\venv\Scripts\python.exe backend\tests\single_user_e2e_qa.py
```

### Audit Results: 100% Pass Rate (13/13)
```
================================================================================
DATASENTRY QA AUDIT SUMMARY REPORT
================================================================================
[PASS] Health Check                             : Status: 200
[PASS] Local Storage Breakdown                  : Total Size: 0.14 MB, Total Files: 5
[PASS] Settings Read & Update                   : Saved style: SOLID_BLACK
[PASS] Document Uploads (PDF, DOCX, Image)      : PDF, DOCX, and PNG uploaded cleanly
[PASS] Sensitive PII Detection                  : Aadhaar, PAN, Email, IFSC, UPI, Name detected
[PASS] Explainable Privacy Risk Scoring         : Score: 82.1/100, Level: CRITICAL
[PASS] Custom Sensitive Rule Addition           : Registered custom internal code finding
[PASS] Permanent Redaction Execution            : Redacted 8 entities into sanitized output
[PASS] 5-Point Forensic Leak Verification       : Verdict: PASSED, Checks: 5/5 passed, Leaks: 0
[PASS] Document & Report Downloads              : Original, Redacted, and Compliance PDF report
[PASS] Backup Export & Temp Cleanup             : Cleared temp files and downloaded ZIP snapshot
[PASS] Audit Trail Logging                      : Recorded 25 tamper-evident audit events
[PASS] Document Safe Deletion                   : Deleted doc and verified 404
--------------------------------------------------------------------------------
TOTAL: 13 | PASSED: 13 | FAILED: 0 | SUCCESS RATE: 100.0%
================================================================================
```

---

## 8. License

This project is licensed under the MIT License.
