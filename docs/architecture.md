# DataSentry – System Architecture & Data Flow

## 1. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Client ["Client Browser (React 19 + TypeScript)"]
        UI["Tailwind CSS + shadcn/ui UI"]
        AuthContext["Auth State (JWT Token Manager)"]
        APIClient["Axios API Client (Interceptor Guard)"]
    end

    subgraph Gateway ["Reverse Proxy / Gateway (Nginx / Vite)"]
        Proxy["Nginx / Vite Proxy (:5173 / :80)"]
    end

    subgraph Backend ["DataSentry Backend Services (FastAPI)"]
        APIRouter["FastAPI REST Router (/api/v1)"]
        AuthService["Auth & Session Security (BCrypt + JWT)"]
        AuditService["Tamper-Evident Audit Service"]
        
        subgraph Pipeline ["Intelligent Processing & Redaction Pipeline"]
            Extractor["Document Extractor (PDF, DOCX, Images)"]
            OCREngine["OpenCV Preprocessor + Tesseract OCR"]
            HybridDetector["Hybrid Sensitive Data Detector"]
            IndianRecognizers["Indian Recognizers (Verhoeff / PAN / IFSC)"]
            RiskEngine["Explainable Risk Scoring Engine (0-100)"]
            Redactor["Permanent Redaction Engine (Glyph & XML Purge)"]
            Verifier["Multi-Layer Forensic Verification Suite"]
        end
    end

    subgraph Storage ["Persistence Layer"]
        DB[("PostgreSQL / SQLite Storage")]
        Disk[("Encrypted Local Disk Vault (/storage)")]
    end

    UI --> APIClient
    APIClient --> Proxy
    Proxy --> APIRouter
    APIRouter --> AuthService
    APIRouter --> Extractor
    Extractor --> OCREngine
    Extractor --> HybridDetector
    HybridDetector --> IndianRecognizers
    HybridDetector --> RiskEngine
    APIRouter --> Redactor
    Redactor --> Verifier
    APIRouter --> AuditService
    AuthService --> DB
    AuditService --> DB
    Redactor --> Disk
    Verifier --> Disk
```

---

## 2. Document Processing & Redaction Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Compliance Analyst
    participant Frontend as DataSentry React Frontend
    participant API as FastAPI REST Gateway
    participant AI as AI & Hybrid Detection Engine
    participant Redact as Permanent Redaction Engine
    participant Verif as Forensic Verification Engine
    participant Vault as File Storage & Audit Log

    User->>Frontend: Upload Document (PDF/DOCX/PNG)
    Frontend->>API: POST /api/documents/upload (Multipart)
    API->>Vault: Store file with randomized UUID
    API-->>Frontend: Return Document Metadata
    Frontend->>API: POST /api/documents/{id}/analyze
    API->>AI: Extract Text & Word Bounding Rectangles
    AI->>AI: Run Deterministic Patterns, Verhoeff & Luhn Checksums
    AI->>AI: Run NLP Named Entity Recognition (spaCy)
    AI->>AI: Compute Explainable Risk Score (0-100)
    AI-->>API: Return Entities, Categories & Severity Breakdown
    API->>Vault: Record Document Analysis & Entities
    API-->>Frontend: Display Highlighting & Interactive Preview
    User->>Frontend: Select Entities & Choose Redaction Style
    Frontend->>API: POST /api/documents/{id}/redact
    API->>Redact: Purge underlying text glyphs, XML nodes, or pixels
    Redact->>Vault: Save protected file copy
    API->>Verif: Re-open protected file & run multi-layer extraction check
    Verif-->>API: Zero residual leaks verified (PASSED)
    API->>Vault: Log tamper-evident audit trail
    API-->>Frontend: Verification Report & Download Ready
    User->>Frontend: Download Protected File & PDF Privacy Report
```

---

## 3. Technology Stack Breakdown

| Layer | Technologies Selected | Rationale & Enterprise Justification |
| :--- | :--- | :--- |
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, Lucide Icons, Recharts | High performance, strict type safety, responsive cybersecurity SaaS styling, and dynamic charts. |
| **Backend API** | Python 3.11, FastAPI, Pydantic v2, Starlette, Uvicorn | Async performance, strict data validation, automated OpenAPI/Swagger generation. |
| **Database** | PostgreSQL (Production) / SQLite (Local Dev Fallback), SQLAlchemy 2.0 Async, aiosqlite, Alembic | ACID transactions, UUID keys, non-blocking asynchronous I/O. |
| **AI / NLP** | spaCy (`en_core_web_sm`), Microsoft Presidio Analyzer & Anonymizer, Custom RegEx Recognizers | Hybrid architecture: deterministic pattern recognition for 100% precision on identifiers alongside contextual NLP for named entities. |
| **Document Processing** | PyMuPDF (`fitz`), pdfplumber, python-docx, Pillow, OpenCV, Tesseract OCR | Native PDF glyph-level manipulation, document XML parsing, image deskewing and contrast optimization. |
| **Reporting** | ReportLab Platypus Engine | Professional multi-page downloadable PDF compliance and audit reports. |
