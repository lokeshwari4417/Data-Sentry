# DataSentry – User Manual & Operating Guide

Welcome to **DataSentry – Intelligent Personal Data Protection Platform**. This user manual guides you through every step of scanning, auditing, and permanently redacting confidential information from your documents.

---

## 1. Getting Started

### Step 1: Account Registration
1. Navigate to the landing page at `http://localhost:5173`.
2. Click **Protect My Document** or **Get Started**.
3. Enter your full name, valid work email, and a secure password (minimum 8 characters).
4. Click **Create Account**. You will be logged in automatically and redirected to your Security Command Center dashboard.

---

## 2. Uploading Documents

1. Click **Upload Document** on the sidebar or top navigation bar.
2. Drag and drop your file into the designated upload area or click to browse.
   - **Supported formats**: PDF (`.pdf`), Word (`.docx`), Images (`.png`, `.jpg`, `.jpeg`, `.tiff`).
   - **Maximum file size**: 25 MB.
3. DataSentry validates the format and size, stores the file securely, and immediately initiates the AI detection and OCR pipeline.

---

## 3. Reviewing Document Analysis & Privacy Risk Score

1. Once analysis completes, you are directed to the **Analysis Results** page.
2. Review the **Overall Privacy Risk Score (0–100 Index)**:
   - `0 - 29 (LOW)`: Minor or zero sensitive findings.
   - `30 - 59 (MEDIUM)`: Standard contact information or low-impact identifiers.
   - `60 - 79 (HIGH)`: Government IDs (PAN, Passport, Voter ID) or medical identifiers.
   - `80 - 100 (CRITICAL)`: Exposed Aadhaar numbers, credit card credentials, bank accounts, or secret keys.
3. Use the **Category Filters** (`Personal`, `Financial`, `Confidential`, `Other`) to inspect individual findings.
4. Click any finding to inspect its page and location in the **Document Text Inspector**.

---

## 4. Configuring & Applying Permanent Redaction

1. Click **Enter Redaction Studio**.
2. **Select Entities to Redact**:
   - By default, all detected sensitive items are selected.
   - You can uncheck false positives or select/deselect all.
3. **Choose Redaction Style**:
   - **Solid Black Box**: Destructive black rectangle permanently wiping underlying text.
   - **Token Replacement**: Replaces sensitive text with `[REDACTED]`.
   - **Category Label**: Replaces text with contextual badges such as `[AADHAAR_REDACTED]` or `[PAN_REDACTED]`.
   - **Custom Solid Color**: Allows picking any hex color overlay.
4. **Add Custom Region (Optional)**: If you notice any proprietary term or internal project code you wish to redact, enter the text in the "Add Custom Sensitive Text" box and click "Add Entity".
5. Click **Apply Permanent Redaction**.

---

## 5. Verification & Download

1. DataSentry executes irreversible underlying glyph removal and OpenXML scrubbing, and immediately runs the **Multi-Layer Forensic Verification Suite**.
2. On the **Verification Screen**, verify that all checks passed:
   - `FILE_INTEGRITY_CHECK`: Verified file opens without corruption.
   - `TEXT_LAYER_ELIMINATION`: Verified sensitive strings cannot be extracted.
   - `DOCUMENT_XML_SCRUBBING`: Verified OpenXML contains zero sensitive fragments.
   - `METADATA_SANITIZATION`: Verified author and document properties are clean.
3. Click **Download Protected Document** to save the sanitized file.
4. Click **Download PDF Audit Report** to download an official summary report for compliance or sharing records.

---

## 6. Document Vault & Audit History

- **Document Vault (`/documents`)**: View all uploaded files, check statuses, filter by filename, download protected versions, or permanently delete documents.
- **Audit Trail (`/audit`)**: Inspect cryptographic timestamps of every document upload, analysis, redaction approval, and download.
- **Settings (`/settings`)**: Update your profile password, adjust automated verification preferences, and configure data retention policies.
