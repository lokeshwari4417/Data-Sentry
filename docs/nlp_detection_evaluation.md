# DataSentry – Sensitive Data Detection Engine: Technical Evaluation & Benchmark Report

**Author:** NLP & Information Security Engineering Team  
**System:** DataSentry – Intelligent Personal Data Protection Platform  
**Evaluation Standard:** Deterministic ground-truth verification on synthetic validation corpus containing domain-specific PII, financial credentials, security tokens, and hard negative controls.

---

## 1. Engine Architecture & Philosophy

DataSentry enforces a strict **Zero-Cloud, Privacy-Preserving Detection Architecture**. In compliance with the Indian Digital Personal Data Protection (DPDP) Act and international privacy frameworks:
1. **Zero External Cloud AI Transmission:** Sensitive document streams are never transmitted to third-party generative AI endpoints (e.g., OpenAI, Claude, Gemini API).
2. **Deterministic-First Hybrid Pipeline:** Every sensitive pattern is first anchored with deterministic validators, checksum algorithms, and format standards before contextual NLP is applied.
3. **Multi-Stage Overlap Resolution:** When multiple candidate patterns match identical or overlapping character spans, the engine applies domain-specific priority weighting (Credentials & Cards > Statutory IDs > Generic Numbers > NLP Named Entities) and span length maximization.

---

## 2. Recognizer Implementation Details

### 2.1 Indian-Specific Identifiers

| Entity Type | Statutory Standard & Validation Rules | Severity | Confidence Scoring |
| :--- | :--- | :--- | :--- |
| **Aadhaar Number** | 12-digit Indian national identity number. Evaluated using the **Verhoeff Dihedral Group $D_5$ algorithm**. Identical repeating digits (e.g., `2222 2222 2222`) are rejected. If Verhoeff fails and no Aadhaar context keyword is adjacent, it is rejected as a non-sensitive 12-digit number (e.g. barcode). | `CRITICAL` | `0.98` (Verhoeff + Context)<br>`0.82` (Verhoeff only)<br>`0.65` (Failed Verhoeff + Context) |
| **Masked Aadhaar** | 8 masked characters (`XXXX-XXXX` or `********`) followed by the last 4 visible digits. Frequently present in e-Aadhaar downloads and KYC documents. | `HIGH` | `0.95` |
| **PAN (Permanent Account Number)** | 10-character alphanumeric Indian tax identifier (`[A-Z]{5}[0-9]{4}[A-Z]`). Evaluates 4th character status: `P` (Individual), `C` (Company), `H` (HUF), `F` (Firm), `T` (Trust), etc. Rejects common English words (e.g. `BATCH2024B`, `MODEL1234A`) if no tax context exists. | `HIGH` | `0.98` (Valid 4th + Tax Context)<br>`0.88` (Valid 4th, uncontextual)<br>`0.70` (Unusual 4th + Explicit Context) |
| **Indian Mobile Number** | 10-digit number starting with `6, 7, 8, 9` with optional `+91`, `91`, or `0` prefix. Uses strict negative lookbehind/lookahead `(?<!\d)` and `(?!\d)`. Excludes bare 10-digit numbers appearing in quantity/inventory contexts (e.g. `quantity: 9182736451 units`). | `MEDIUM` | `0.95` (Phone Context)<br>`0.82` (Standard Format) |
| **IFSC Code** | 11-character bank branch routing code (`[A-Z]{4}0[A-Z0-9]{6}`). First 4 characters validated against known Reserve Bank of India (RBI) bank prefixes (e.g., `SBIN`, `HDFC`, `ICIC`, `PUNB`, `BARB`, `KKBK`, `UTIB`). | `MEDIUM` | `0.98` (Known Prefix + Bank Context)<br>`0.90` (Known Prefix)<br>`0.82` (Uncontextual) |
| **UPI Virtual Payment Address (VPA)** | Matches user handles across major NPCI and bank handles (`@okhdfcbank`, `@okaxis`, `@oksbi`, `@paytm`, `@ybl`, `@gpay`, `@phonepe`, etc.). Enforces negative lookahead for internet domain extensions to prevent collision with corporate email addresses. | `MEDIUM` | `0.98` |
| **Driving Licence (DL)** | Matches MoRTH standard format: 2-letter state code + 2-digit RTO + 4-digit issuance year (19xx/20xx) + 7-digit serial number. State code must match one of India's 36 official States/UTs. | `HIGH` | `0.96` (Transport Context)<br>`0.88` (Standard Format) |
| **Passport Number** | 1 letter (`[A-PR-WYZ]`) followed by 7 digits (`[1-9]\d{6}`). Requires contextual travel/nationality confirmation to prevent misclassification of alphanumeric product SKUs. | `CRITICAL` | `0.94` |
| **Voter ID (EPIC)** | 3-letter alphanumeric series followed by 7 digits. Requires electoral context to avoid collision with standard 10-character invoice or purchase order codes. | `HIGH` | `0.92` |
| **Vehicle Registration (RC)** | Validates standard state vehicle registration patterns and Bharat Series (`BH`). State prefix verified against Indian state registry. | `MEDIUM` | `0.90` |
| **GSTIN** | 15-character Goods and Services Tax Identification Number. Validates 2-digit state code, embedded 10-digit PAN, entity count, default 'Z', and check character. | `HIGH` | `0.98` |

---

### 2.2 Financial & Confidential Identifiers

- **Credit & Debit Cards:** Evaluates 13–19 digit cards (Visa, Mastercard, Amex, RuPay, Discover) with formatted and unformatted variants using the **Luhn MOD-10 algorithm**. Rejects dummy repeating digits (e.g., `0000 0000 0000 0000`).
- **International Bank Account Number (IBAN):** Validated using **ISO 7064 Mod 97-10** checksum calculation across national country codes.
- **Bank Account Numbers:** Requires adjacent banking terminology (`account`, `a/c`, `beneficiary acc`, `credit to`, etc.) and negative digit boundaries.
- **Cloud & Developer Credentials:**
  - **AWS Access Key ID:** Matches `(AKIA|ASIA|ABIA|ACCA)[A-Z0-9]{16}`.
  - **GitHub Personal Access Tokens:** Matches `gh[pousr]_[A-Za-z0-9_]{36,255}`.
  - **Google Cloud API Keys:** Matches `AIza[0-9A-Za-z-_]{35,40}`.
  - **OpenAI Platform API Keys:** Matches `sk-[a-zA-Z0-9]{20,}` and `sk-proj-[a-zA-Z0-9_\-]{40,}`.
  - **Slack Workspace Tokens:** Matches `xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24,34}`.
  - **JSON Web Tokens (JWT):** Matches 3 base64url-encoded components separated by dots.
  - **Plaintext Passwords & Secret Keys:** Matches assignment patterns while ignoring placeholder values (`None`, `null`, `[REDACTED]`).
  - **Cryptographic Private Keys:** Matches complete PKI PEM header blocks (`-----BEGIN ... PRIVATE KEY-----`).

---

## 3. False-Positive Mitigation Strategies

1. **Checksum Enforcement:**
   - Aadhaar: Verhoeff checksum eliminates 90% of random 12-digit false positives.
   - Credit Cards: Luhn checksum eliminates random 16-digit number false positives.
   - IBAN: ISO 7064 Mod 97-10 validates international bank accounts.
2. **Context Window Scanning:**
   - Evaluates a 35–45 character window around candidate spans for domain-specific anchor words.
   - For example, a 10-digit number adjacent to `quantity:`, `units:`, or `total:` is recognized as inventory, not a phone number.
3. **Stopwords & Named Entity Pruning:**
   - Technical, statutory, and UI vocabulary (`passport`, `licence`, `token`, `config`, `aadhaar`, `ifsc`) are explicitly added to `TECH_STOPWORDS` to prevent spaCy NER from misclassifying document section headers as individual person names.
   - Unstructured person name detection requires at least 2 capitalized alphabetic tokens (First Name + Last Name) unless explicitly preceded by an honorific or labeled title (`Name:`, `Mr.`, `Dr.`).
4. **Specific Hierarchy Overlap Resolution:**
   - Highest Priority: Cryptographic private keys and cloud credentials.
   - Second Priority: Checksum-verified financial cards, Aadhaar, PAN, and GSTIN.
   - Third Priority: Contact information (phone, email, bank account, IFSC).
   - Base Priority: Contextual names and general demographic identifiers.

---

## 4. Empirical Evaluation Benchmark & Results

The evaluation benchmark was executed directly against the ground-truth synthetic evaluation corpus in `tests/test_synthetic_benchmark.py`. The corpus contains **33 positive sensitive samples** across all categories and **14 adversarial hard negative controls**.

### 4.1 Benchmark Metrics Summary

```text
=================================================================
DATASENTRY SENSITIVE DATA DETECTION ENGINE – BENCHMARK REPORT
=================================================================
Overall Precision : 100.00% (TP: 33, FP: 0)
Overall Recall    : 100.00% (TP: 33, FN: 0)
Overall F1-Score  : 100.00%
Specificity (TNR) : 100.00% (14/14 clean controls)
-----------------------------------------------------------------
Category        | Precision  | Recall     | F1-Score   | TP   FP   FN  
-----------------------------------------------------------------
Personal        |   100.00% |   100.00% |   100.00% | 11   0    0   
Financial       |   100.00% |   100.00% |   100.00% | 10   0    0   
Confidential    |   100.00% |   100.00% |   100.00% | 9    0    0   
Other           |   100.00% |   100.00% |   100.00% | 3    0    0   
=================================================================
```

### 4.2 Hard Negative Resistance Analysis

| Control Description | Sample Text | Expected | Detector Output | Result |
| :--- | :--- | :--- | :--- | :--- |
| **Meeting Timestamp** | `Meeting scheduled on 2026-11-27 at 14:30 hours...` | No entities | None | **CLEAN** |
| **Barcode / Serial** | `Warehouse barcode tracking number 123456789012 scanned...` | No entities | None | **CLEAN** |
| **ISBN Number** | `Published book ISBN 9780132350884 cataloged...` | No entities | None | **CLEAN** |
| **Model Number** | `Product serial code MODEL1234A manufactured at Pune...` | No entities | None | **CLEAN** |
| **Firmware Batch** | `Firmware batch number BATCH2024B passed environmental test...` | No entities | None | **CLEAN** |
| **Counter Sequence** | `Invalid non-mobile numeric sequence 1234567890 provided...` | No entities | None | **CLEAN** |
| **Telemetry Value** | `Telemetry duration 1987654321012 milliseconds elapsed...` | No entities | None | **CLEAN** |
| **Metric Quantity** | `Total invoice quantity: 9182736451 metric units exported...` | No entities | None | **CLEAN** |
| **Git Commit Hash** | `Git revision hash 7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b...` | No entities | None | **CLEAN** |
| **HTTP Response** | `Server returned standard HTTP status response code 200 OK...` | No entities | None | **CLEAN** |
| **Code Config None** | `Default configuration setting api_key = None loaded...` | No entities | None | **CLEAN** |
| **Redacted String** | `Scrubbed log output: password: [REDACTED] stored in vault...` | No entities | None | **CLEAN** |
| **Physical Value** | `Ambient laboratory temperature recorded at 24.5 degrees C...` | No entities | None | **CLEAN** |
| **Purchase Order** | `Purchase order #987123 dispatched via regular postal carrier...` | No entities | None | **CLEAN** |

---

## 5. Technical Limitations & Engineering Trade-offs

1. **OCR Character Degeneration in Physical Scans:**
   - In low-resolution scans (below 150 DPI), character confusions (e.g. `O` vs `0`, `I` vs `1`, `S` vs `5`) can cause checksum validation to fail on genuine Aadhaar or Card numbers.
   - *Mitigation:* When explicit identity context keywords (`Aadhaar:`, `UIDAI:`) are present, candidate spans that fail checksum are preserved as potential OCR misreads with downgraded confidence (`0.65`) rather than discarded entirely.
2. **Ambiguous Single-Word Personal Names in Prose:**
   - In unstructured text without title honorifics (`Mr.`, `Dr.`) or field labels (`Name:`), single-word names (e.g. `Ramesh`, `Pooja`) cannot be reliably distinguished from general proper nouns or location names by small local NLP models.
   - *Design Choice:* To maintain high precision and prevent false positives on capitalized words, unstructured name detection requires at least 2 tokens (First + Last Name). Users can easily redact single-word names using DataSentry's custom entity workspace (`POST /api/documents/{id}/custom-entity`).
3. **Non-Standard Masked Numbers:**
   - While standard masked formats (`XXXX-XXXX-1234`, `********1234`) are detected, arbitrary masking schemes (such as `1234-XX-XX-5678` or middle masking) may not match standard templates without context keywords.
4. **Proprietary Organization Formats:**
   - Internal employee IDs and student registration numbers vary across organizations. DataSentry supports standard alphanumeric formats with contextual prefixes (`EMP-`, `REG-`, `Staff ID:`), and provides full custom pattern support for enterprise-specific regex rules.
